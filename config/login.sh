# Sourced by the interactive login shell.
case $- in
    *i*)
        if [ "${TERM-}" = linux ] && [ -t 0 ] && [ -t 1 ] &&
           [ -z "${SSH_CONNECTION-}${SSH_TTY-}${DISPLAY-}${WAYLAND_DISPLAY-}${TTY_KO_ACTIVE-}" ] &&
           [ -r /dev/fb0 ] && [ -w /dev/fb0 ] &&
           [ ! -e "$HOME/.disable-fbterm" ]; then
            case "$(tty)" in
                /dev/tty[1-9]|/dev/tty[1-9][0-9])
                    "$HOME/.config/tty-ko/launch" && exit 0
                    echo 'tty-ko failed. Keeping the login shell.' >&2
                    ;;
            esac
        fi
        ;;
esac
