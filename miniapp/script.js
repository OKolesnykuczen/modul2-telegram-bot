
const tg = window.Telegram?.WebApp || null;

let currentTask = "";
let currentInventory = [];
let pendingType = "";

const QUEST_TASKS = [
    "Знайди стародавній храм і розгадай його таємницю! 🏛️",
    "Відшукай загублену карту скарбів! 🗺️",
    "Перетни чарівний ліс і знайди вихід! 🌲",
    "Допоможи мандрівнику знайти дорогу додому! 🧭",
    "Знайди таємничий артефакт у горах! 💎"
];

const INVENTORY_POOL = [
    "Меч ⚔️",
    "Щит 🛡️",
    "Зілля 🧪",
    "Карта 🗺️",
    "Смолоскип 🔥",
    "Компас 🧭"
];

const MOODS = [
    "Сьогодні провідник сповнений енергії! 🚀",
    "Провідник у чудовому настрої! 🌟",
    "Провідник готовий до нових пригод! 🧭",
    "Сьогодні на нас чекають великі відкриття! 🗺️"
];

if (tg) {
    tg.ready();
    tg.expand();

    tg.MainButton.hide();

    tg.MainButton.onClick(() => {
        if (pendingType === "quest" && currentTask) {
            const data = {
                type: "quest",
                task: currentTask
            };

            tg.sendData(JSON.stringify(data));
        }

        if (pendingType === "inventory" && currentInventory.length > 0) {
            const data = {
                type: "inventory",
                items: currentInventory
            };

            tg.sendData(JSON.stringify(data));
        }
    });
}

const questButton = document.getElementById("quest-button");
const questText = document.getElementById("quest-text");

const inventoryButton = document.getElementById("inventory-button");
const inventoryList = document.getElementById("inventory-list");

const moodButton = document.getElementById("mood-button");
const moodText = document.getElementById("mood-text");

questButton.addEventListener("click", () => {
    currentTask = QUEST_TASKS[
        Math.floor(Math.random() * QUEST_TASKS.length)
    ];

    questText.textContent = currentTask;

    pendingType = "quest";

    if (tg) {
        tg.MainButton.setText("Надіслати завдання в чат 🚀");
        tg.MainButton.show();
    }
});

inventoryButton.addEventListener("click", () => {
    currentInventory = [];

    while (currentInventory.length < 3) {
        const item = INVENTORY_POOL[
            Math.floor(Math.random() * INVENTORY_POOL.length)
        ];

        if (!currentInventory.includes(item)) {
            currentInventory.push(item);
        }
    }

    inventoryList.innerHTML = "";

    currentInventory.forEach((item) => {
        const li = document.createElement("li");
        li.textContent = item;
        inventoryList.appendChild(li);
    });

    pendingType = "inventory";

    if (tg) {
        tg.MainButton.setText("Надіслати спорядження в чат 🎒");
        tg.MainButton.show();
    }
});

moodButton.addEventListener("click", () => {
    const mood = MOODS[
        Math.floor(Math.random() * MOODS.length)
    ];

    moodText.textContent = mood;
});
