
const initializePage = () => {

    // ВЫПАДАЮЩЕЕ МЕНЮ

    const menuToggle = document.querySelector("#menu-toggle");
    const siteMenu = document.querySelector("#site-menu");

    if (menuToggle && siteMenu) {
        menuToggle.addEventListener("click", () => {
            const isOpen = !siteMenu.hidden;

            siteMenu.hidden = isOpen;
            menuToggle.classList.toggle("active", !isOpen);
            menuToggle.setAttribute("aria-expanded", String(!isOpen));
        });

        document.addEventListener("click", event => {
            if (
                !siteMenu.hidden &&
                !siteMenu.contains(event.target) &&
                !menuToggle.contains(event.target)
            ) {
                siteMenu.hidden = true;
                menuToggle.classList.remove("active");
                menuToggle.setAttribute("aria-expanded", "false");
            }
        });

        document.addEventListener("keydown", event => {
            if (event.key === "Escape") {
                siteMenu.hidden = true;
                menuToggle.classList.remove("active");
                menuToggle.setAttribute("aria-expanded", "false");
            }
        });
    }
    
// СЛАЙДЕР ГЛАВНОЙ СТРАНИЦЫ

document.querySelectorAll(".home-slider").forEach((slider) => {
    const slides = Array.from(slider.querySelectorAll(".home-slide"));
    const dots = Array.from(slider.querySelectorAll(".home-slider-dot"));
    const previousButton = slider.querySelector(".home-slider-prev");
    const nextButton = slider.querySelector(".home-slider-next");
    const currentCounter = slider.querySelector(".home-slider-current");

    if (slides.length < 2 || !previousButton || !nextButton) {
        return;
    }

    const prefersReducedMotion = window.matchMedia(
        "(prefers-reduced-motion: reduce)"
    ).matches;

    const autoplayDelay = Number(slider.dataset.autoplay) || 6500;
    let currentIndex = Math.max(
        0,
        slides.findIndex((slide) => slide.classList.contains("is-active"))
    );
    let autoplayTimer = null;

    function showSlide(index) {
        currentIndex = (index + slides.length) % slides.length;

        slides.forEach((slide, slideIndex) => {
            const isActive = slideIndex === currentIndex;
            slide.classList.toggle("is-active", isActive);
            slide.setAttribute("aria-hidden", String(!isActive));
        });

        dots.forEach((dot, dotIndex) => {
            const isActive = dotIndex === currentIndex;
            dot.classList.toggle("is-active", isActive);
            dot.setAttribute("aria-current", String(isActive));
        });

        if (currentCounter) {
            currentCounter.textContent = String(currentIndex + 1).padStart(2, "0");
        }
    }

    function stopAutoplay() {
        window.clearInterval(autoplayTimer);
        autoplayTimer = null;
    }

    function startAutoplay() {
        stopAutoplay();

        if (prefersReducedMotion || document.hidden) {
            return;
        }

        autoplayTimer = window.setInterval(() => {
            showSlide(currentIndex + 1);
        }, autoplayDelay);
    }

    previousButton.addEventListener("click", () => {
        showSlide(currentIndex - 1);
        startAutoplay();
    });

    nextButton.addEventListener("click", () => {
        showSlide(currentIndex + 1);
        startAutoplay();
    });

    dots.forEach((dot) => {
        dot.addEventListener("click", () => {
            const targetIndex = Number(dot.dataset.slideTo);

            if (Number.isInteger(targetIndex)) {
                showSlide(targetIndex);
                startAutoplay();
            }
        });
    });

    slider.addEventListener("pointerenter", stopAutoplay);
    slider.addEventListener("pointerleave", startAutoplay);
    slider.addEventListener("focusin", stopAutoplay);
    slider.addEventListener("focusout", (event) => {
        if (!slider.contains(event.relatedTarget)) {
            startAutoplay();
        }
    });

    slider.addEventListener("keydown", (event) => {
        if (event.key === "ArrowLeft") {
            event.preventDefault();
            showSlide(currentIndex - 1);
            startAutoplay();
        } else if (event.key === "ArrowRight") {
            event.preventDefault();
            showSlide(currentIndex + 1);
            startAutoplay();
        }
    });

    document.addEventListener("visibilitychange", () => {
        if (document.hidden) {
            stopAutoplay();
        } else {
            startAutoplay();
        }
    });

    showSlide(currentIndex);
    startAutoplay();
});

// ПОИСК ПОЛЬЗОВАТЕЛЕЙ

    const searchInput = document.querySelector("#user-search-input");
    const resultsContainer = document.querySelector("#search-results");
    const spinner = document.querySelector("#search-spinner");
    const emptyHint = document.querySelector("#search-empty-hint");
    const clearFiltersButton = document.querySelector("#clear-search-filters");

    if (searchInput && resultsContainer) {

        let searchTimeout = null;
        let requestController = null;

        function getSelectedInterests() {
            return Array.from(
                document.querySelectorAll(
                    'input[name="interests"]:checked'
                )
            ).map(input => input.value);
        }

        function closeResults() {
            resultsContainer.hidden = true;
            resultsContainer.innerHTML = "";

            if (emptyHint) {
                emptyHint.hidden = false;
            }

            searchInput.setAttribute("aria-expanded", "false");
        }

        function showMessage(message) {
            resultsContainer.innerHTML = "";

            const messageElement = document.createElement("div");
            messageElement.className = "search-message";
            messageElement.textContent = message;

            resultsContainer.appendChild(messageElement);
            resultsContainer.hidden = false;

            if (emptyHint) {
                emptyHint.hidden = true;
            }

            searchInput.setAttribute("aria-expanded", "true");
        }

        
        function showUsers(users) {
            resultsContainer.innerHTML = "";

            if (users.length === 0) {
                showMessage("Пользователи не найдены");
                return;
            }

            users.forEach(user => {
                const link = document.createElement("a");

                link.className = "search-result";
                link.href = `/userprofile/${encodeURIComponent(user.username)}/`;
                link.setAttribute("role", "option");

                // АВАТАРКА
                const avatar = document.createElement("span");
                avatar.className = "search-result-avatar";

                if (user.avatar_url) {
                    const image = document.createElement("img");

                    image.src = user.avatar_url;
                    image.alt = `Аватар ${user.username}`;

                    // Если изображение не загрузилось — показываем первую букву
                    image.addEventListener("error", () => {
                        avatar.innerHTML = "";
                        avatar.textContent = user.username.charAt(0).toUpperCase();
                    }, { once: true });

                    avatar.appendChild(image);
                } else {
                    avatar.textContent = user.username.charAt(0).toUpperCase();
                }

                // ИНФОРМАЦИЯ О ПОЛЬЗОВАТЕЛЕ
                const info = document.createElement("span");
                info.className = "search-result-info";

                const name = document.createElement("span");
                name.className = "search-result-name";
                name.textContent = user.username;

                info.appendChild(name);

                if (user.common_interests_count > 0) {
                    const common = document.createElement("span");
                    common.className = "search-result-common";
                    common.textContent =
                        `Общих интересов: ${user.common_interests_count}`;

                    info.appendChild(common);
                }

                link.appendChild(avatar);
                link.appendChild(info);

                resultsContainer.appendChild(link);
            });

            resultsContainer.hidden = false;

            if (emptyHint) {
                emptyHint.hidden = true;
            }

            searchInput.setAttribute("aria-expanded", "true");
        }


        async function searchUsers() {
            const query = searchInput.value.trim();
            const interests = getSelectedInterests();

            if (!query && interests.length === 0) {
                closeResults();
                return;
            }

            if (requestController) {
                requestController.abort();
            }

            const controller = new AbortController();
            requestController = controller;

            const params = new URLSearchParams();

            if (query) {
                params.set("q", query);
            }

            interests.forEach(interest => {
                params.append("interests", interest);
            });

            if (spinner) {
                spinner.hidden = false;
            }

            try {
                console.log("URL поиска:", `/search-users/?${params.toString()}`);

                const response = await fetch(
                    `/search-users/?${params.toString()}`,
                    {
                        method: "GET",
                        headers: {
                            "X-Requested-With": "XMLHttpRequest"
                        },
                        signal: controller.signal
                    }
                );

                if (!response.ok) {
                    const errorText = await response.text();

                    console.error("Статус ответа:", response.status);
                    console.error("Ответ сервера:", errorText);

                    throw new Error("Ошибка поиска");
                }

                const data = await response.json();
                showUsers(data.users);

            } catch (error) {
                if (error.name !== "AbortError") {
                    showMessage("Не удалось выполнить поиск");
                    console.error(error);
                }
            } finally {
                if (requestController === controller) {
                    requestController = null;

                    if (spinner) {
                        spinner.hidden = true;
                    }
                }
            }
        }



        function scheduleSearch() {
            clearTimeout(searchTimeout);

            if (requestController) {
                requestController.abort();
                requestController = null;
            }

            if (spinner) {
                spinner.hidden = true;
            }

            searchTimeout = setTimeout(searchUsers, 300);
        }

        // Поиск при вводе никнейма
        searchInput.addEventListener("input", scheduleSearch);

        // Поиск при выборе интересов
        document.querySelectorAll(
            'input[name="interests"]'
        ).forEach(checkbox => {
            checkbox.addEventListener("change", scheduleSearch);
        });

        // Сброс выбранных интересов
        if (clearFiltersButton) {
            clearFiltersButton.addEventListener("click", () => {
                document.querySelectorAll(
                    'input[name="interests"]'
                ).forEach(checkbox => {
                    checkbox.checked = false;
                });

                scheduleSearch();
            });
        }
        
        // Закрытие результатов по Escape
        searchInput.addEventListener("keydown", event => {
            if (event.key === "Escape") {
                closeResults();
                searchInput.blur();
            }
        });
    }

// ВСПЛЫВАЮЩИЕ УВЕДОМЛЕНИЯ

function showToast(message, type = "success") {
    const toast = document.createElement("div");

    toast.className = `site-toast site-toast-${type}`;
    toast.textContent = message || "Действие выполнено.";

    document.body.appendChild(toast);

    requestAnimationFrame(() => {
        toast.classList.add("show");
    });

    setTimeout(() => {
        toast.classList.remove("show");

        setTimeout(() => {
            toast.remove();
        }, 300);

    }, 3000);
}

// МОДАЛЬНОЕ ОКНО ПОДТВЕРЖДЕНИЯ

const confirmOverlay = document.querySelector("#confirm-overlay");
const confirmCancel = document.querySelector("#confirm-cancel");
const confirmAccept = document.querySelector("#confirm-accept");

let confirmCallback = null;

function showConfirm(callback) {
    if (!confirmOverlay || !confirmCancel || !confirmAccept) {
        showToast("Не удалось открыть окно подтверждения.", "error");
        return;
    }

    confirmCallback = callback;
    confirmOverlay.classList.add("active");
}

function closeConfirm() {
    if (confirmOverlay) {
        confirmOverlay.classList.remove("active");
    }

    confirmCallback = null;
}

if (confirmCancel) {
    confirmCancel.addEventListener("click", closeConfirm);
}

if (confirmOverlay) {
    confirmOverlay.addEventListener("click", (event) => {
        if (event.target === confirmOverlay) {
            closeConfirm();
        }
    });
}

if (confirmAccept) {
    confirmAccept.addEventListener("click", () => {
        if (confirmCallback) {
            const callback = confirmCallback;
            closeConfirm();
            callback();
        }
    });
}


// ДЕЙСТВИЯ СИСТЕМЫ ДРУЗЕЙ

const friendContainers = document.querySelectorAll(
    "#friend-actions, .friends-page"
);

const friendUrls = {
    send: "/friends/send/",
    cancel: "/friends/cancel/",
    accept: "/friends/accept/",
    reject: "/friends/reject/",
    remove: "/friends/remove/"
};

// Отправка запроса на сервер
async function executeFriendAction(button, container, action) {

    const url = friendUrls[action];

    const csrfToken = container.querySelector(
        '[name="csrfmiddlewaretoken"]'
    )?.value || document.querySelector(
        '[name="csrfmiddlewaretoken"]'
    )?.value;

    if (!csrfToken) {
        showToast("Не удалось получить CSRF-токен.", "error");
        return;
    }

    const data = new URLSearchParams();

    if (action === "send") {
        data.set("user_id", container.dataset.userId);

    } else if (action === "remove") {
        data.set(
            "user_id",
            button.dataset.userId || container.dataset.userId
        );

    } else {
        data.set(
            "request_id",
            button.dataset.requestId || container.dataset.requestId
        );
    }

    button.disabled = true;

    try {
        const response = await fetch(url, {
            method: "POST",
            headers: {
                "Content-Type": "application/x-www-form-urlencoded",
                "X-CSRFToken": csrfToken,
                "X-Requested-With": "XMLHttpRequest"
            },
            body: data.toString()
        });

        const result = await response.json();

        if (!response.ok || !result.success) {
            throw new Error(
                result.message || "Не удалось выполнить действие."
            );
        }

        const successMessages = {
            send: "Заявка в друзья отправлена.",
            cancel: "Заявка в друзья отменена.",
            accept: "Заявка принята. Теперь вы друзья!",
            reject: "Заявка отклонена.",
            remove: "Пользователь удалён из друзей."
        };

        showToast(result.message || successMessages[action]);

        setTimeout(() => {
            window.location.reload();
        }, 3500);

    } catch (error) {
        showToast(error.message, "error");
        button.disabled = false;
        console.error("Ошибка системы друзей:", error);
    }
}

    // СЛАЙДЕР АВТОРИЗАЦИИ

    const authSlides = document.querySelectorAll(".auth-slide");
    const authPrevButton = document.querySelector(".auth-prev");
    const authNextButton = document.querySelector(".auth-next");

    if (
        authSlides.length > 0 &&
        authPrevButton &&
        authNextButton
    ) {
        let currentAuthSlide = 0;
        let authSliderInterval;

        function showAuthSlide(index) {
            authSlides[currentAuthSlide].classList.remove("active");

            currentAuthSlide = (index + authSlides.length) % authSlides.length;

            authSlides[currentAuthSlide].classList.add("active");
        }

        function startAuthSlider() {
            clearInterval(authSliderInterval);

            authSliderInterval = setInterval(() => {
                showAuthSlide(currentAuthSlide + 1);
            }, 5000);
        }

        authPrevButton.addEventListener("click", () => {
            showAuthSlide(currentAuthSlide - 1);
            startAuthSlider();
        });

        authNextButton.addEventListener("click", () => {
            showAuthSlide(currentAuthSlide + 1);
            startAuthSlider();
        });

        startAuthSlider();
    }

// Обработчики кнопок
friendContainers.forEach(container => {

    container.addEventListener("click", (event) => {

        const button = event.target.closest("button[data-action]");

        if (!button || !container.contains(button)) {
            return;
        }

        const action = button.dataset.action;

        if (!friendUrls[action]) {
            return;
        }

        // Для удаления сначала показываем окно подтверждения
        if (action === "remove") {
            showConfirm(() => {
                executeFriendAction(button, container, action);
            });

            return;
        }

        executeFriendAction(button, container, action);

    });
    });

// РЕДАКТОР СОЦИАЛЬНЫХ КОНТАКТОВ

const socialLinksList = document.querySelector("#social-links-list");
const socialAddButton = document.querySelector("#social-add-button");
const socialSelector = document.querySelector("#social-network-selector");
const socialSelect = document.querySelector("#social-network-select");

if (
    socialLinksList &&
    socialAddButton &&
    socialSelector &&
    socialSelect
) {

    // Открытие и закрытие списка социальных сетей
    socialAddButton.addEventListener("click", () => {
        socialSelector.hidden = !socialSelector.hidden;
    });

    // Добавление выбранной социальной сети
    socialSelect.addEventListener("change", () => {
        const network = socialSelect.value;

        if (!network) {
            return;
        }

        const networkNames = {
            telegram: "Telegram",
            instagram: "Instagram",
            vk: "ВКонтакте",
            discord: "Discord"
        };

        if (!networkNames[network]) {
            return;
        }

        const item = document.createElement("div");
        item.className = "social-link-item";

        const hiddenInput = document.createElement("input");
        hiddenInput.type = "hidden";
        hiddenInput.name = "social_network";
        hiddenInput.value = network;

        const content = document.createElement("div");
        content.className = "social-link-content";

        const label = document.createElement("label");
        label.textContent = networkNames[network];

        const input = document.createElement("input");
        input.type = "url";
        input.name = "social_url";
        input.placeholder = "Вставь ссылку на профиль";

        const removeButton = document.createElement("button");
        removeButton.type = "button";
        removeButton.className = "social-remove-button";
        removeButton.textContent = "×";
        removeButton.setAttribute("aria-label", "Удалить контакт");

        content.append(label, input);
        item.append(hiddenInput, content, removeButton);

        socialLinksList.appendChild(item);

        socialSelector.hidden = true;
        socialSelect.value = "";

        updateSocialAddButton();

        input.focus();
    });

    // Удаление контакта
    socialLinksList.addEventListener("click", (event) => {
        const removeButton = event.target.closest(
            ".social-remove-button"
        );

        if (!removeButton) {
            return;
        }

        removeButton.closest(".social-link-item").remove();

        updateSocialAddButton();
    });

    // Обновление текста кнопки
    function updateSocialAddButton() {
        const hasContacts = socialLinksList.children.length > 0;

        socialAddButton.textContent = hasContacts
            ? "+ Добавить ещё"
            : "+ Добавить";
    }

        updateSocialAddButton();
        }

        };

        if (document.readyState === "loading") {
            document.addEventListener("DOMContentLoaded", initializePage);
        } 
        else {
            initializePage();
        }
        