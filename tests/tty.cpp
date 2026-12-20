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
	unsigned bells = 0, sets = 0, clears = 0, palette = 0;
	void request(RequestType type, u32 value) override {
		if (type == Bell) ++bells;
		if (type == PaletteSet) { ++sets; palette = value; }
		if (type == PaletteClear) ++clears;
	}
	Terminal() { VTerm::resize(160, 30); }
	void feed(const char *s) { input((const u8 *)s, strlen(s)); }
	void drawChars(CharAttr, u16, u16, u16, u16, u16 *, bool *) override {}
	u32 paletteRgb(u8 index) const override { return index * 0x010101u; }
	void sendBack(const s8 *s) override { reply += s; }
};

// Compare the complete stream with every possible two-way split and
// one byte per read. Interleaving writers changes the stream itself.
static void checkStream(const std::string &input, const std::string &expected,
                        const char *position, bool palette = false)
{
	for (size_t i = 0; i <= input.size(); ++i) {
		Terminal t;
		if (i == 0) {
			for (unsigned char byte : input)
				t.input(&byte, 1);
		} else {
			t.feed(input.substr(0, i).c_str());
			if (i < input.size()) t.feed(input.substr(i).c_str());
		}
		t.feed("\033[6n");
		assert(t.reply == position);
		assert(t.bells == 0);
		assert(t.sets == unsigned(palette) && t.clears == unsigned(palette));
		if (palette) assert(t.palette == 0xa12bc34);
		unsigned x = 0, y = 0;
		for (char c : expected) {
			if (c == '\n') { ++y; x = 0; }
			else assert(t.charCode(x++, y) == c);
		}
	}
}

static void checkOsc()
{
	const char *sequences[] = {
		"\033]0;title\007", "\033]2;title\033\\", "\033]11;rgb:00/00/00\234",
		"\033];title\007", "\033]\007", "\033]\234", "\033]0;\033\\",
		"\033]0;P1234567R\007", "\033]8;;https://example.org\033\\",
		"\033]2;시title\007", "\033]2;\302\234text\033\\",
		"\033]2;\360\237\234\200text\234",
		"\033]0;bad\030", "\033]0;bad\032", "\033]0;bad\033[31m"
	};
	for (auto seq : sequences)
		checkStream(std::string("A") + seq + "B", "AB", "\033[1;3R");
	checkStream("A\033]Pa12bC34\033]0;x\007\033]RB", "AB", "\033[1;3R", true);
	checkStream("A\033]0;bad\r\nB", "A\nB", "\033[2;2R");
	// A cursor command before the final backslash interrupts the OSC.
	checkStream("A\033]2;hi\033\033[2;1H\\B", "A\n\\B", "\033[2;3R");
	checkStream("A\033]2;hi\033\\\033[2;1HB", "A\nB", "\033[2;2R");
	Terminal t;
	t.feed("A\033]0;bad");
	t.feed(std::string(65536, 'x').c_str());
	t.feed("\r\nB");
	assert(t.charCode(0, 0) == 'A' && t.charCode(0, 1) == 'B');
	t.feed("\033]0;bad\nC");
	assert(t.charCode(1, 2) == 'C');
	t.feed("\033]0;bad\rD");
	assert(t.charCode(0, 2) == 'D');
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
