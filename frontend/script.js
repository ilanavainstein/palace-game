const API = "http://localhost:8000";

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
function cardImage(card) {
    const img = document.createElement("img");
    if (card === null || card === undefined) {
        img.src = "images/cards/back.png";
        img.alt = "face-down card";
    } else {
        img.src = `images/cards/${card.number}_${card.suit}.png`;
        img.alt = cardText(card);
    }
    img.classList.add("card-img");
    return img;
}

let animating = false;
const sleep = ms => new Promise(resolve => setTimeout(resolve, ms));

function describe(record) {
    const cards = record.cards ? record.cards.map(cardText).join(", ") : "";
    const who = record.player === VIEWER ? "You" :  `Player ${record.player}`;
    let goAgain = "";
    if (record.winner === null) {
        goAgain = record.player === VIEWER ? " Go again. " : ` Player ${record.player} goes again. `;
    }
    let pickUp = record.picked_up > 1 ? `${record.picked_up} cards` : `${record.picked_up} card `;

    let comment = "";
    if (record.action === "play") {
        comment += `${who} played ${cards}. `;
    } else if (record.action === "flip" || record.action === "risk") {
        if (record.success) {
            comment += `${who} picked ${cards}. Success! `;
        } else {
            comment += `${who} picked ${cards}. Pick up ${pickUp}! `;
        }
    } else if (record.action === "pick up") {
        comment += `${who} picked up ${pickUp}. `
    } else if (record.action === "setup") {
        comment += `${who} picked ${cards}. `
    }
    if (record.burned) {
        if (record.reason_burned === "2") {
            comment += `Reset!${goAgain} `;
        } else if (record.reason_burned === "10") {
            comment += `Bomb!${goAgain} `;
        } else if (record.reason_burned === "4") {
            comment += `Four of a kind!${goAgain} `;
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
        document.getElementById("message").hidden = false;
        document.getElementById("message").textContent = describe(step.record);
        await sleep(((step.record.go_again || step.record.action !== "play") && step.record.player !== VIEWER) ? 1800 : 1000);
    }
    animating = false;
    document.getElementById("new-game").disabled = false;
    render(data.state);
}

async function start(numPlayers = 2) {
    const response = await fetch(`${API}/games?num_players=${numPlayers}`, {method: "POST"});
    const data = await response.json();
    game_id = data.id;
    selected = [];
    document.getElementById("message").hidden = true;
    document.getElementById("start-screen").hidden = true;
    document.getElementById("game").hidden = false;
    document.getElementById("status").textContent = "";
    document.getElementById("message").textContent = "";
    render(data.state);
}

function cardButton(card, onClick) {
    const button = document.createElement("button");
    button.appendChild(cardImage(card));
    if(onClick) {
        button.addEventListener("click", () => onClick(card));
    }
    button.classList.add("card-btn");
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

function renderZone(container, cards, active, view) {
    container.innerHTML = "";
    for (const card of cards) {
        let button;
        if(active) {
            const clickable = isSelected(card) || canSelect(card, view);
            button = cardButton(card, clickable ? toggleCard : null);
            if (!clickable) button.disabled = true;
            if (isSelected(card)) button.classList.add("selected");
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
        button.appendChild(cardImage());
        button.disabled = !active;
        if(active) button.addEventListener("click", () => postAction("play", {position: i}));
        button.classList.add("card-btn");
        container.appendChild(button);
    }
}

function renderSlots(container, slots, active, view) {
    container.innerHTML = "";
    slots.forEach((card) => {
        const slot = document.createElement("div");
        if (card === null) {
            slot.appendChild(cardImage());
        } else {
            let button;
            if(active) {
                const clickable = isSelected(card) || canSelect(card, view);
                button = cardButton(card, clickable ? toggleCard : null);
                if (!clickable) button.disabled = true;
                if (isSelected(card)) button.classList.add("selected");
            } else {
                button = cardButton(card);
                button.disabled = true;
            }
            slot.appendChild(button);
        }
        container.append(slot);
    });
}

function render(view) {
    console.log(view);
    currentView = view;
    document.getElementById("status").textContent = ""
    
    // you
    const setup = view.actions.includes("setup");
    renderZone(document.getElementById("hand"), view.you.hand, (setup || view.playing_deck === "hand") && !animating, view);
    document.getElementById("hand").classList.add("card-row")
    document.getElementById("hand").classList.toggle("crowded", view.you.hand.length > 7);
    document.getElementById("face-up").innerHTML = "";
    if (view.you.face_up.length > 0 || view.phase === "setup") {
        renderSlots(document.getElementById("face-up"), view.you.face_up_slots, view.playing_deck === "face_up" && !animating, view);
    }
    document.getElementById("face-up").classList.add("card-row");
    document.getElementById("face-down").innerHTML = "";
    if (view.you.face_up.length === 0) {
        renderFaceDown(document.getElementById("face-down"), view.you.face_down_count, view);
        document.getElementById("face-down").classList.add("card-row");
    }
    document.getElementById("you").classList.toggle("playing", view.turn === VIEWER && !animating && view.winner === null);

    const button = document.getElementById("submit");
    const action = submitAction(view);
    button.hidden = action === null;
    if (action) button.textContent = action.label;

    // opponents
    const opponents = document.getElementById("opponents");
    opponents.innerHTML = "";
    for (const opp of view.opponents) {
        const box = document.createElement("div");
        box.classList.add("opponent");

        const label = document.createElement("p");
        label.textContent = `Player ${opp.index}`;
        label.classList.add("player-label");
        box.appendChild(label);

        if (opp.face_up.length !== 0 || view.phase === "setup") {
            const oppFaceUp = document.createElement("div");
            oppFaceUp.classList.add("card-row");
            renderSlots(oppFaceUp, opp.face_up_slots, false, view);
            box.appendChild(oppFaceUp);
        }
    
        if (opp.face_up.length === 0) {
            const oppFaceDown = document.createElement("div");
            oppFaceDown.classList.add("card-row");
            for (let i=0; i<opp.face_down_count; i++) oppFaceDown.appendChild(cardImage());
            box.appendChild(oppFaceDown);  
        }

        const oppHand = document.createElement("div");
        oppHand.classList.add("opp-hand");
        for (let i=0; i<opp.hand_count; i++) oppHand.appendChild(cardImage());
        box.appendChild(oppHand);
    
        box.classList.toggle("playing", view.turn === opp.index && view.winner === null);
        opponents.appendChild(box);
    }

    // table
    const table = document.getElementById("table");
    table.innerHTML = "";
    const wordBomb = view.bomb.count == 1 ? "card" : "cards";
    const wordDiscard = view.discard.count == 1 ? "card" : "cards";
    const wordDraw = view.draw_count == 1 ? "card" : "cards"; 

    // bomb pile
    const bombBox = document.createElement("div");
    const bombCard = document.createElement("div");
    if (view.bomb.top) {
        bombCard.appendChild(cardImage(view.bomb.top));
    } else {
        bombCard.classList.add("empty");
    }
    bombBox.appendChild(bombCard);

    const bombText = document.createElement("p")
    bombText.textContent = `${view.bomb.count} ${wordBomb} in bomb pile`
    bombBox.appendChild(bombText);
    
    // discard pile
    const discardBox = document.createElement("div");
    discardBox.classList.add("discard-box");
    const discardButton = document.createElement("button");
    if (view.discard.top) {
        discardButton.classList.add("card-btn");
        discardButton.appendChild(cardImage(view.discard.top));
    } else {
        discardButton.classList.add("empty");
    }
    const canPickUp = view.actions.includes("pick up") && !animating;
    discardButton.disabled = !canPickUp;
    if (canPickUp) discardButton.addEventListener("click", () => postAction("pick_up"));
    discardBox.appendChild(discardButton);

    if (view.discard.top && view.discard.top.number === 9) {
        const effective = document.createElement("span");
        effective.classList.add("effective");
        const effectiveText = view.discard.effective === null ? "empty" : cardText(view.discard.effective);
        effective.textContent = `(${effectiveText})`;
        discardBox.appendChild(effective);
    }

    const discardText = document.createElement("p");
    discardText.textContent = `${view.discard.count} ${wordDiscard} in discard pile`;
    discardBox.appendChild(discardText);

    // draw pile
    const drawBox = document.createElement("div");
    const drawButton = document.createElement("button");
    if (view.draw_count > 0) {
        drawButton.classList.add("card-btn");
        drawButton.appendChild(cardImage());
        const canRisk = view.actions.includes("risk") && !animating;
        drawButton.disabled = !canRisk;
        if (canRisk) drawButton.addEventListener("click", () => postAction("risk"));
    } else {
        drawButton.classList.add("empty");
        drawButton.disabled = true;
    }
    drawBox.appendChild(drawButton);

    const drawText = document.createElement("p");
    drawText.textContent = `${view.draw_count} ${wordDraw} in draw pile`;
    drawBox.appendChild(drawText);

    bombBox.classList.add("table-box");
    discardBox.classList.add("table-box");
    drawBox.classList.add("table-box");
    table.appendChild(bombBox);
    table.appendChild(discardBox);
    table.appendChild(drawBox);
}

async function postAction(path, body = {}) {
    if (animating) return;
    if (path !== "setup" && path !== "play" && path !== "pick_up" && path !== "risk") {
        console.log("Not a valid action");
        return;
    }
    const response = await fetch(`${API}/games/${game_id}/${path}`, {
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