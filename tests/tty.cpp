#include <cassert>
#include <cstring>
#include <string>
#include "shell.h"

IoDispatcher *IoDispatcher::createInstance() { return nullptr; }
u16 VTerm::init_history_lines() { return 0; }
u8 VTerm::init_default_color(bool fg) { return fg ? 7 : 0; }
bool VTerm::init_ambiguous_wide() { return false; }
void Shell::initWordChars(s8 *buf, u32 len) { memset(buf, 0, len); }

struct Terminal : Shell {
	std::string reply;
	unsigned bells = 0, clears = 0, palette = 0;
	void request(RequestType type, u32 value) override {
		if (type == Bell) ++bells;
		if (type == PaletteSet) palette = value;
		if (type == PaletteClear) ++clears;
	}
	Terminal() { VTerm::resize(160, 30); }
	void feed(const char *s) { input((const u8 *)s, strlen(s)); }
	void drawChars(CharAttr, u16, u16, u16, u16, u16 *, bool *) override {}
	u32 paletteRgb(u8 index) const override { return index * 0x010101u; }
	void sendBack(const s8 *s) override { reply += s; }
};

static void checkOsc()
{
	const char *sequences[] = {
		"\033]0;title\007", "\033]2;title\033\\", "\033]11;rgb:00/00/00\234",
		"\033]2;시title\007", "\033]2;\302\234text\033\\",
		"\033]2;\360\237\234\200text\234",
		"\033]0;bad\030", "\033]0;bad\032", "\033]0;bad\033[31m"
	};
	for (auto seq : sequences) {
		std::string input = std::string("A") + seq + "B";
		for (size_t i = 1; i < input.size(); ++i) {
			Terminal t;
			t.feed(input.substr(0, i).c_str());
			t.feed(input.substr(i).c_str());
			assert(t.charCode(0, 0) == 'A' && t.charCode(1, 0) == 'B');
			assert(t.bells == 0);
		}
	}
	Terminal t;
	t.feed("A\033]0;bad");
	t.feed(std::string(65536, 'x').c_str());
	t.feed("\r\nB");
	assert(t.charCode(0, 0) == 'A' && t.charCode(0, 1) == 'B');
	t.feed("\033]0;bad\nC");
	assert(t.charCode(1, 2) == 'C');
	t.feed("\033]0;bad\rD");
	assert(t.charCode(0, 2) == 'D');
	t.feed("\033]Pa12bC34\033]R");
	assert(t.palette == 0xa12bc34 && t.clears == 1);
}

int main()
{
	checkOsc();
	Terminal query;
	query.feed("\033]11;?\234");
	assert(query.reply == "\033]11;rgb:0000/0000/0000\033\\");
	Terminal t;
	// RGB components 11 and 12 must not switch character sets.
	t.feed("\033[38;2;12;11;255;48;2;41;65;89m한글");
	assert(t.charCode(0, 0) == 0xd55c && t.charCode(2, 0) == 0xae00);
	assert(t.charAttr(0, 0).fcolor == 0x10c0bff);
	assert(t.charAttr(0, 0).bcolor == 0x1294159);
	t.feed("\033[38;5;214;48;5;17mA");
	assert(t.charAttr(4, 0).fcolor == 214 && t.charAttr(4, 0).bcolor == 17);
	t.feed("\033]8;;https://example.org\033\\B\033]8;;\033\\C");
	assert(t.charCode(5, 0) == 'B' && t.charCode(6, 0) == 'C');
	t.feed("\033[?1000h\033[?1002h\033[?1003h\033[?1006h");
	t.mouseInput(143, 29, Wheel, WheelDown);
	t.mouseInput(0, 0, Wheel, WheelUp);
	t.mouseInput(5, 3, Move, LeftButton);
	t.mouseInput(5, 3, Release, LeftButton);
	assert(t.reply == "\033[<65;144;30M\033[<64;1;1M\033[<32;6;4M\033[<0;6;4m");
	t.reply.clear();
	t.feed("\033[?1006l\033[?1003l\033[?1002l\033[?1000l");
	t.mouseInput(0, 0, Move, NoButton);
	assert(t.reply.empty());
}
