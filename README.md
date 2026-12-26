# magical-text-box
a magical mystical *box* that can be mainly interacted with via typing.

The first puzzle, an RFID reader and the lights (APA102 LEDs) work on the board,
whose SD card is read-only. Details: [handover.md](handover.md) (story, next steps) and
[hardware.md](hardware.md) (parts, wiring).

## Play the first puzzle

    python3 game/main.py

The texts are German, in `game/lang/de.toml` and beside each chapter in
`game/chapters/`. `tschüss` ends a visit. Quit with
Ctrl+D. Tests: `python3 -m unittest discover game`.

## Run it on the board

    board/deploy.sh          # test, copy the game over and restart it
    board/reset-progress.sh  # forget solved puzzles and names
    board/print.sh on        # paper printing, off by default (and after a reboot)

Autostart and the read-only card are set up once, see [hardware.md](hardware.md).

## License

<!-- license info -->
<p>
<a rel="license" href="http://creativecommons.org/licenses/by/4.0/">
    <img alt="Creative Commons License" style="border-width:0"
        src="https://i.creativecommons.org/l/by/4.0/88x31.png" />
</a><br />
<span xmlns:dct="http://purl.org/dc/terms/" property="dct:title">
    all files (if not noted otherwise) in magic-text-box
</span> by
<a
    xmlns:cc="http://creativecommons.org/ns#"
    href="https://github.com/s-light/magic-text-box"
    property="cc:attributionName"
    rel="cc:attributionURL">
    Stefan Krüger (s-light)
</a>
are licensed under a<br/>
<a rel="license" href="http://creativecommons.org/licenses/by/4.0/">
    Creative Commons Attribution 4.0 International License
</a>.
</p>

all software parts/files are licensed under [MIT](LICENSE).
The libraries in `game/vendor/` are Adafruit's, see
[game/vendor/README.md](game/vendor/README.md).
<!-- license info end -->
