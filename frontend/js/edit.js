
import { api } from "./api.js";

// Получаем ID книги из адресной строки
const params = new URLSearchParams(window.location.search);
const id = params.get("id");

// Загружаем книгу
async function loadListing() {

    try {

        // Получаем книгу с сервера
        const listing = await api(`/listings/${id}`);

        // Заполняем форму данными
        document.getElementById("title").value = listing.title;
        document.getElementById("description").value = listing.description || "";
        document.getElementById("price").value = listing.price;
        document.getElementById("category").value = listing.category;
        document.getElementById("city").value = listing.city;
        document.getElementById("image_url").value = listing.image_url || "";
        document.getElementById("phone").value = listing.phone || "";

    } catch (error) {

        alert(error.message);

    }
}

// Сохраняем изменения
async function editListing() {

    // Получаем новые данные
    const title = document.getElementById("title").value;
    const description = document.getElementById("description").value;
    const price = Number(document.getElementById("price").value);
    const category = document.getElementById("category").value;
    const city = document.getElementById("city").value;
    const image_url = document.getElementById("image_url").value;
    const phone = document.getElementById("phone").value;

    try {

        // Отправляем PUT-запрос
        await api(`/listings/${id}`, {
            method: "PUT",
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

        alert("Книга обновлена!");

        window.location.href = "index.html";

    } catch (error) {

        alert(error.message);

    }
}

// Обработка формы
document.getElementById("editForm").addEventListener("submit", function(event) {

    event.preventDefault();

    editListing();

});

// Загружаем данные при открытии страницы
if (id) {
    loadListing();
} else {
    alert("ID книги не указан");
    window.location.href = "index.html";
}
