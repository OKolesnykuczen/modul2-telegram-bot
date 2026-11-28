
const QUEST_TASKS = [
    "Розгадай загадку сфінкса біля входу до печери.",
    "Знайди загублений караван у пустелі.",
    "Збери п'ять чарівних артефактів.",
    "Проведи загін через туманний ліс до вежі чаклуна.",
    "Відкрий печатку на дверях затонулого храму."
];

const INVENTORY_POOL = [
    "Смолоскип",
    "Мотузка",
    "Компас",
    "Зілля лікування",
    "Карта підземелля",
    "Сталевий кинджал"
];

const MOOD_PHRASES = [
    "Сповнений енергії та готовий підкорювати гори!",
    "Задумливо дивлюся на зоряне небо...",
    "Трохи втомився біля багаття, але чекаю на похід.",
    "Сьогодні відчуваю, що нас чекає неймовірна пригода!",
    "Спокійний і зосереджений. Готовий до будь-яких випробувань!"
];

const questText = document.getElementById("quest-text");
const questButton = document.getElementById("quest-button");
const inventoryList = document.getElementById("inventory-list");
const inventoryButton = document.getElementById("inventory-button");

const moodText = document.getElementById("mood-text");
const moodButton = document.getElementById("mood-button");

questButton.addEventListener("click", function () {
    const randomIndex = Math.floor(Math.random() * QUEST_TASKS.length);
    questText.textContent = QUEST_TASKS[randomIndex];
});

inventoryButton.addEventListener("click", function () {
    const pool = INVENTORY_POOL.slice();
    const chosenItems = [];

    while (chosenItems.length < 3) {
        const randomIndex = Math.floor(Math.random() * pool.length);
        chosenItems.push(pool.splice(randomIndex, 1)[0]);
    }

    inventoryList.innerHTML = "";

    chosenItems.forEach(function (item) {
        const listItem = document.createElement("li");
        listItem.textContent = item;
        inventoryList.appendChild(listItem);
    });
});

moodButton.addEventListener("click", function () {
    const randomIndex = Math.floor(Math.random() * MOOD_PHRASES.length);
    moodText.textContent = MOOD_PHRASES[randomIndex];
});
