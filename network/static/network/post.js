function getCookie(name) {
    let cookieValue = null;
    if (document.cookie && document.cookie !== '') {
        const cookies = document.cookie.split(';');
        for (let i = 0; i < cookies.length; i++) {
            const cookie = cookies[i].trim();
            // Does this cookie string begin with the name we want?
            if (cookie.substring(0, name.length + 1) === (name + '=')) {
                cookieValue = decodeURIComponent(cookie.substring(name.length + 1));
                break;
            }
        }
    }
    return cookieValue;
}


addEventListener('DOMContentLoaded', async function () {
    this.document.querySelector('#Post').onclick = async (e) => {
        const content = this.document.querySelector("#post_form_content").value;
        const csrftoken = getCookie('csrftoken')

        const res = await this.fetch("http://localhost:8000/post", {
            method: "POST",
            credentials: 'include',
            headers: {
                'X-CSRFToken': csrftoken,
                'Content-Type': 'application/json'
            },

            body: JSON.stringify({
                "content": content
            }),
        });

        const data = await res.json()

        const alert = this.document.querySelector("#post_success");
        if (data.success) {
            alert.innerHTML = "Successfuly added post";
            alert.classList.add('alert-primary');
        }

        else {
            alert.classList.add('alert-danger');
            data.errors.forEach(error => {
                alert.innerHTML += `<p>${error}</p>`;
            });
        }

        alert.style.display = 'block';
        alert.classList.add("custom_alert");


        alert.addEventListener('animationend', (e) => {
            alert.style.display = 'none';
            alert.classList.remove(
                'custom_alert',
                "alert-danger",
                'alert-primary');
            alert.innerHTML = "";
        });

    }
});
