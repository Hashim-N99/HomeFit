document.addEventListener("DOMContentLoaded", function () {

    const sidebar = document.getElementById("sidebar");

    const menuToggle = document.getElementById("menuToggle");

    const overlay = document.getElementById("sidebarOverlay");

    if (sidebar && menuToggle && overlay) {

        function setSidebar(open) {

            sidebar.classList.toggle("open", open);

            overlay.classList.toggle("active", open);

            menuToggle.setAttribute(
                "aria-expanded",
                String(open)
            );

        }

        menuToggle.addEventListener("click", function () {

            const isOpen = sidebar.classList.contains("open");

            setSidebar(!isOpen);

        });

        overlay.addEventListener("click", function () {

            setSidebar(false);

            menuToggle.focus();

        });

        document.addEventListener("keydown", function (event) {

            if (event.key === "Escape" &&
                sidebar.classList.contains("open")) {

                setSidebar(false);

                menuToggle.focus();

            }

        });

        window.addEventListener("resize", function () {

            if (window.innerWidth > 900) {

                setSidebar(false);

            }

        });

    }

});