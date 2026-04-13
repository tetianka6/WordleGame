(() => {
    const form = document.getElementById("guess-form");
    const input = document.getElementById("guess-input");
    const body = document.body;

    if (!form || !input) {
        return;
    }

    const isGameOver = body.dataset.gameOver === "true";
    const wordLength = Number(body.dataset.wordLength || 5);

    if (!isGameOver) {
        input.focus();
    }

    form.addEventListener("submit", (event) => {
        const value = input.value.trim();
        // #region agent log
        fetch("http://127.0.0.1:7850/ingest/cd875b21-4f00-49c3-870f-b71b5e75ba78", {
            method: "POST",
            headers: {
                "Content-Type": "application/json",
                "X-Debug-Session-Id": "c16252",
            },
            body: JSON.stringify({
                sessionId: "c16252",
                runId: "post-fix",
                hypothesisId: "H1",
                location: "game/static/game/game.js:submit_handler",
                message: "Client submit attempt",
                data: {
                    value,
                    length: value.length,
                    wordLength,
                    preventedByLength: value.length !== wordLength,
                },
                timestamp: Date.now(),
            }),
        }).catch(() => {});
        // #endregion
        if (value.length !== wordLength) {
            event.preventDefault();
            return;
        }
        input.value = value.toLowerCase();
    });
})();
