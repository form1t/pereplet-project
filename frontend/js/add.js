
import { api } from "./api.js";

// Добавление книги
async function addListing() {

    // Получаем данные формы
    const title = document.getElementById("title").value;
    const description = document.getElementById("description").value;
    const price = Number(document.getElementById("price").value);
    const category = document.getElementById("category").value;
    const city = document.getElementById("city").value;
    const image_url = document.getElementById("image_url").value;
    const phone = document.getElementById("phone").value;

    try {

        // Отправляем книгу на сервер
        const response = await api("/listings/", {
            method: "POST",
            body: JSON.stringify({
                title: title,
                description: description,
                price: price,
                category: category,
                city: city,
                image_url: image_url || null,
                phone: phone || null
            })
        });

        // Проверяем результат
        alert("Книга добавлена в лавку!");

        window.location.href = "index.html";

    } catch (error) {

        alert(error.message);

    }
}

// Обработка формы
document.getElementById("addForm").addEventListener("submit", function(event) {

    event.preventDefault();

    addListing();

});
