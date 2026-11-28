
import { api } from "./api.js";

// Загружаем мои книги
async function loadMyListings() {

    try {

        // Получаем книги пользователя
        const listings = await api("/listings/my");

        const listingsBlock = document.getElementById("listings");

        listingsBlock.innerHTML = "";

        // Перебираем книги
        listings.forEach(function(item) {

            const card = document.createElement("div");

            card.className = "card";

            card.innerHTML = `
                <img src="${item.image_url || "https://placehold.co/400x250?text=No+Cover"}" alt="Обложка книги">

                <div class="card-content">

                    <h3>${item.title}</h3>

                    <p class="price">${item.price} ₽</p>

                    <p class="card-info">
                        ${item.city} · ${item.category}
                    </p>

                    <div class="seller-contacts">
                        <p class="seller-name">Продавец: ${item.owner_name}</p>
                        ${item.phone ? `<p>Телефон: <a href="tel:${item.phone}">${item.phone}</a></p>` : ""}
                        ${item.owner_email ? `<p>Почта: <a href="https://mail.google.com/mail/?view=cm&amp;fs=1&amp;to=${encodeURIComponent(item.owner_email)}" target="_blank" rel="noopener noreferrer">${item.owner_email}</a></p>` : ""}
                    </div>

                    ${item.is_sold ? '<span class="sold">Продано</span>' : ""}

                    <div class="card-buttons">

                        <button class="editBtn">
                            Редактировать
                        </button>

                        <button class="deleteBtn btn-danger">
                            Удалить
                        </button>

                    </div>

                </div>
            `;

            // Переход к редактированию
            card.querySelector(".editBtn").addEventListener("click", function() {

                window.location.href = `edit.html?id=${item.id}`;

            });

            // Удаление книги
            card.querySelector(".deleteBtn").addEventListener("click", async function() {

                if (!confirm("Удалить книгу?")) {
                    return;
                }

                try {

                    await api(`/listings/${item.id}`, {
                        method: "DELETE"
                    });

                    alert("Книга удалена!");

                    loadMyListings();

                } catch (error) {

                    alert(error.message);

                }

            });

            listingsBlock.appendChild(card);

        });

    } catch (error) {

        alert(error.message);

        if (error.message) {
            window.location.href = "login.html";
        }

    }
}

// Загружаем книги при открытии страницы
loadMyListings();
