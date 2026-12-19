for (const button of document.querySelectorAll("#start-screen button")) {
    button.addEventListener("click", () => {
        start(Number(button.dataset.players));
        document.getElementById("new-game").hidden = false;
    });
}

const help = document.getElementById("instructions");
document.getElementById("help-button").addEventListener("click", () => {
    help.hidden = !help.hidden;
});
document.getElementById("close-help").addEventListener("click", () => {
    help.hidden = true;
});

document.getElementById("new-game").addEventListener("click", () => {
    document.getElementById("start-screen").hidden = false;
    document.getElementById("game").hidden = true;
    document.getElementById("new-game").hidden = true;
})

let currentView = null;
let game_id = null;
let selected = [];
const VIEWER = 0;

const NAMES = {11:"J", 12:"Q", 13:"K", 14:"A"};
const SUITS = {hearts: "♥", diamonds: "♦", spades: "♠", clubs: "♣"};
function cardText(card) {
    return (NAMES[card.number] || card.number) + SUITS[card.suit];
}

let animating = false;
const sleep = ms => new Promise(resolve => setTimeout(resolve, ms));

function describe(record) {
    const cards = record.cards ? record.cards.map(cardText).join(", ") : "";
    const who = record.player === VIEWER ? "You" :  `Player ${record.player}`;
    let goAgain = "";
    if (record.winner === null) {
        goAgain = record.player === VIEWER ? " Go again." : ` Player ${record.player} goes again.`;
    }
    let pickUp = record.picked_up > 1 ? `${record.picked_up} cards` : `${record.picked_up} card`;

    let comment = "";
    if (record.action === "play") {
        comment += `${who} played ${cards}.\n`;
    } else if (record.action === "flip" || record.action === "risk") {
        if (record.success) {
            comment += `${who} picked ${cards}. Success!\n`;
        } else {
            comment += `${who} picked ${cards}. Pick up ${pickUp}!\n`;
        }
    } else if (record.action === "pick up") {
        comment += `No legal moves. ${who} picked up ${pickUp}.`
    }
    if (record.burned) {
        if (record.reason_burned === "2") {
            comment += `Reset!${goAgain}\n`;
        } else if (record.reason_burned === "10") {
            comment += `Bomb!${goAgain}\n`;
        } else if (record.reason_burned === "4") {
            comment += `Four of a kind!${goAgain}\n`;
        }
    }
    if (record.winner !== null) {
        if (record.winner === VIEWER) {
            comment += "You win!";
        } else {
            comment += `Player ${record.winner} wins!`;
        }
    }
    return comment;
}

async function showResponse(data) {
    animating = true;
    document.getElementById("new-game").disabled = true;
    for (const step of data.steps || []) {
        render(step.state);
        document.getElementById("message").textContent = describe(step.record);
        await sleep((step.record.go_again || step.record.action !== "play") ? 1800 : 1000);
    }
    animating = false;
    document.getElementById("new-game").disabled = false;
    render(data.state);
}

async function start(numPlayers = 2) {
    const response = await fetch(`http://localhost:8000/games?num_players=${numPlayers}`, {method: "POST"});
    const data = await response.json();
    game_id = data.id;
    selected = [];
    document.getElementById("start-screen").hidden = true;
    document.getElementById("game").hidden = false;
    document.getElementById("status").textContent = "";
    document.getElementById("message").textContent = "";
    render(data.state);
}

function cardButton(card, onClick) {
    const button = document.createElement("button");
    button.textContent = cardText(card);
    if(onClick) {
        button.addEventListener("click", () => onClick(card));
    }
    return button;
}

function sameCard(card1, card2) {
    return card1.number === card2.number && card1.suit === card2.suit;
}

function isSelected(card) {
    return selected.some(c => sameCard(c, card));
}

function canSelect(card, view) {
    if (view.actions.includes("setup")) {
        return selected.length < 3;
    } else if (view.playing_deck === "face_down") {
        return selected.length < 1;
    } else if (view.actions.includes("play")) {
        const candidate = [...selected, card];
        return view.legal_moves.some(move => candidate.every(c => move.some(m => sameCard(c,m))));
    }
    return false;
}

function selectionIsLegalMove(view) {
    if (selected && Number.isInteger(selected[0])) {
        return view.playing_deck === "face_down" && selected.length === 1;
    }
    return view.legal_moves.some(move => move.length == selected.length && selected.every(c => move.some(m => sameCard(m,c))));
}

function toggleCard(card) {
    if(isSelected(card)) {
        selected = selected.filter(c => !sameCard(c, card));
    } else if (canSelect(card, currentView)) {
        selected.push(card);
    }
    render(currentView);
}

function renderZone(container, cards, active, view) {
    container.innerHTML = "";
    for (const card of cards) {
        let button;
        if(active) {
            const clickable = isSelected(card) || canSelect(card, view);
            button = cardButton(card, clickable ? toggleCard : null);
            if (!clickable) button.disabled = true;
            if (isSelected(card)) button.style.background = "yellow" // change to button.classList.add('selected') later
        } else {
            button = cardButton(card);
            button.disabled = true;
        }
        container.appendChild(button);
    }
}

function renderFaceDown(container, count, view) {
    container.innerHTML = "";
    active = view.playing_deck === "face_down" && !animating;
    for(let i=1; i<count+1; i++) {
        const button = document.createElement("button");
        button.textContent = "?";
        button.disabled = !active;
        if(active) button.addEventListener("click", () => postAction("play", {position: i}));
        container.appendChild(button);
    }
}

function submitAction(view) {
    if (selectionIsLegalMove(view)) {
        if (view.actions.includes("setup")) return {label: "Confirm", run: "setup"};
        if (view.actions.includes("play")) return {label: "Play", run: "play"};
    }
    return null;
}

document.getElementById("submit").addEventListener("click", () => {
    const action = submitAction(currentView);
    if (action) postAction(action.run, {cards: selected});
})

function render(view) {
    console.log(view);
    currentView = view;
    document.getElementById("status").textContent = ""
    
    // you
    const setup = view.actions.includes("setup");
    renderZone(document.getElementById("hand"), view.you.hand, (setup || view.playing_deck === "hand") && !animating, view);
    renderZone(document.getElementById("face-up"), view.you.face_up, view.playing_deck === "face_up" && !animating, view);
    renderFaceDown(document.getElementById("face-down"), view.you.face_down_count, view);

    const button = document.getElementById("submit");
    const action = submitAction(view);
    button.hidden = action === null;
    if (action) button.textContent = action.label;

    // opponents
    const opponents = document.getElementById("opponents");
    opponents.innerHTML = "";
    for(const opp of view.opponents) {
        const line = document.createElement("p");
        const word = opp.hand_count === 1 ? "card" : "cards";
        const face_up_opp = opp.face_up.map(cardText).join(", ") || "none";
        line.textContent = `Player ${opp.index}: ${opp.hand_count} ${word} in hand, ${opp.face_down_count} face-down, face-up: ${face_up_opp}`;
        opponents.appendChild(line);
    }

    // table
    const table = document.getElementById("table");
    table.innerHTML = "";
    const wordBomb = view.bomb.count == 1 ? "card" : "cards";
    const bombTop = view.bomb.top == null ? "" : `${cardText(view.bomb.top)}, `;
    const wordDiscard = view.discard.count == 1 ? "card" : "cards";
    const wordDraw = view.draw_count == 1 ? "card" : "cards"; 

    const bombText = document.createElement("p")
    bombText.textContent = `${bombTop}${view.bomb.count} ${wordBomb} in bomb pile`
    table.appendChild(bombText);

    const discardButton = document.createElement("button");
    discardButton.textContent = view.discard.top == null ? "empty" : cardText(view.discard.top);
    const canPickUp = view.actions.includes("pick up") && !animating;
    discardButton.disabled = !canPickUp;
    if (canPickUp) discardButton.addEventListener("click", () => postAction("pick_up"));
    table.appendChild(discardButton);
    if (view.discard.top && view.discard.top.number === 9) {
        const effective = document.createElement("p");
        const effectiveText = view.discard.effective === null ? "empty" : cardText(view.discard.effective);
        effective.textContent = `(${effectiveText})`;
        table.appendChild(effective);
    }
    const discardText = document.createElement("p");
    discardText.textContent = `${view.discard.count} ${wordDiscard} in discard pile`;
    table.appendChild(discardText);

    if (view.draw_count > 0) {
        const drawButton = document.createElement("button");
        drawButton.textContent = "?";
        const canRisk = view.actions.includes("risk") && !animating;
        drawButton.disabled = !canRisk;
        if (canRisk) drawButton.addEventListener("click", () => postAction("risk"));
        table.appendChild(drawButton);
    }
    const drawText = document.createElement("p");
    drawText.textContent = `${view.draw_count} ${wordDraw} in draw pile`;
    table.appendChild(drawText);

    // status
    const status = document.getElementById("status");
    status.innerHTML = "";
    let turn = view.turn == 0 ? "Your turn, " : `Player ${view.turn}'s turn, `;
    if(view.winner !== null) {
        turn = ""
    }
    const winnerText = view.winner == 0 ? "you" : `player ${view.winner}`;
    const phase = view.phase == "game over" ? `Game over, ${winnerText} won!` : `game in ${view.phase}.`;
    const statusText = document.createElement("p");
    statusText.textContent = `${turn}${phase}`;
    status.appendChild(statusText);
}

async function postAction(path, body = {}) {
    if (animating) return;
    if (path !== "setup" && path !== "play" && path !== "pick_up" && path !== "risk") {
        console.log("Not a valid action");
        return;
    }
    const response = await fetch(`http://localhost:8000/games/${game_id}/${path}`, {
        method: "POST", headers: {"Content-Type": "application/json"}, body: JSON.stringify(body)
    });
    const data = await response.json();
    if (!response.ok) {
        console.log(data.detail);
        document.getElementById("status").textContent = data.detail;
        return;
    }
    selected = []
    await showResponse(data);
}