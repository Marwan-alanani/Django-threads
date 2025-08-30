let posts = []

addEventListener("DOMContentLoaded", async function () {
    // console.log(getCookie('csrftoken'));

    await load_page(1)
});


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

async function load_page(page_number) {
    const path = window.location.pathname.split('/')

    let res = ''
    if (path[1] === 'user') {
        res = await this.fetch(`http://localhost:8000/get_posts?page=${page_number}&&user=${path[2]}`);

    }
    else if (path[1] === 'following') {
        res = await this.fetch(`http://localhost:8000/get_posts?page=${page_number}&&following=${true}`);
    }
    else {
        res = await this.fetch(`http://localhost:8000/get_posts?page=${page_number}`);
    }
    const data = await res.json()
    if (data.success) {

        load_posts(data.posts)
        const next = document.querySelector('#next')
        const previous = document.querySelector('#previous')
        if (data.next_page) {
            next.disabled = false;
            next.onclick = () => {
                load_page(page_number + 1)
            }
        }
        else {
            next.disabled = true;
        }
        if (data.previous_page) {
            previous.disabled = false;
            previous.onclick = () => {
                load_page(page_number - 1)
            }
        }
        else {
            previous.disabled = true;
        }
    }
    // logic for alert in case of failure
    else {

    }
}


function load_posts(posts) {
    const app = document.querySelector('#app')
    // clear previous posts
    app.innerHTML = ''
    posts.forEach(post => {
        let container = document.createElement('div')
        container.classList.add('d-flex', 'flex-column')
        container.classList.add('border', 'm-3', 'p-2')
        create_post(container, post)
        app.appendChild(container)
    });
}

function create_post(container, post) {
    const user_link = document.createElement('a')
    user_link.href = `/user/${post.username}`
    const username = document.createElement('h4')
    user_link.appendChild(username)
    const content = document.createElement('p')
    const edit_button = document.createElement("button")
    const time = document.createElement('p')
    const like_button = document.createElement('i')
    like_button.classList.add('fas', 'fa-heart')
    if (post.liked) {
        like_button.classList.add('unlike_button')
    }
    else {
        like_button.classList.add('like_button')
    }

    const likes = document.createElement('p')
    likes.innerHTML = post.likes
    like_button.addEventListener('click', async (e) => await like_post(e, likes, post.id))

    if (post.editable) {
        edit_button.onclick = async (e) => {
            await edit_form(container, content, post.id);
        }

    }
    else {
        edit_button.disabled = true;
    }



    edit_button.classList.add('btn', 'btn-primary')
    edit_button.style.display = 'block';
    edit_button.style.maxWidth = '100px'



    content.innerHTML = post.content;
    time.innerHTML = post.time
    username.innerHTML = post.username
    edit_button.innerHTML = 'Edit'

    container.appendChild(user_link)
    container.appendChild(content)
    container.appendChild(time)
    container.appendChild(edit_button)
    container.appendChild(likes)
    container.appendChild(like_button)
}


async function like_post(event, like_count, id) {
    const res = await fetch('http://localhost:8000/like/',
        {
            method: 'PUT',
            credentials: 'include',
            headers: {
                'X-CSRFToken': getCookie('csrftoken'),
                "Content-Type": "application/json"
            },
            body: JSON.stringify({
                post_id: id
            })
        },
    )
    const data = await res.json()
    // frontend logic
    if (data.success) {
        like_count.innerHTML = await get_likes(id)
        // liked and unliked logic
        if (data.liked) {
            event.target.classList.remove('like_button')
            event.target.classList.add('unlike_button')
        }
        else {

            event.target.classList.add('like_button')
            event.target.classList.remove('unlike_button')
        }
    }
    else {

    }
}

async function get_likes(post_id) {
    const res = await fetch(`/post_likes/${post_id}`)
    const data = await res.json()
    if (data.success) return data.likes
    return 'unable to like/unlike post at the moment'
}

async function edit_form(container, old_content, post_id) {
    const textArea = document.createElement('textarea')
    textArea.classList.add('form-control')

    const buttons = document.createElement('div')
    buttons.classList.add('d-flex')
    textArea.value = old_content.innerHTML
    const submit = document.createElement('button')
    const cancel = document.createElement('button')
    submit.classList.add('btn', 'btn-primary', 'm-2')
    cancel.classList.add('btn', 'btn-danger', 'm-2')
    cancel.innerHTML = 'Cancel'
    submit.innerHTML = 'Confirm'
    buttons.appendChild(submit)
    buttons.appendChild(cancel)
    const form = document.createElement('div')
    form.append(textArea, buttons)
    old_content.replaceWith(form)
    // container.innerHTML = ""
    // container.appendChild(textArea)
    // container.appendChild(buttons)
    submit.onclick = async () => {
        if (textArea.value.trim().length !== 0) {
            const success = await edit_post(post_id, textArea.value)
            if (success) {
                old_content.innerHTML = textArea.value
                form.replaceWith(old_content)
            }

        }
    }

    cancel.onclick = async () => {
        form.replaceWith(old_content)
    }
}



async function edit_post(post_id, content) {
    const res = await fetch('/edit',
        {
            'method': "PUT",
            'credentials': 'include',
            'headers': {
                'X-CSRFToken': getCookie('csrftoken')
            },
            'body': JSON.stringify({
                post_id: post_id,
                "post_content": content
            })
        }
    )

    const data = await res.json()
    return data.success
}

async function get_post(post_id) {
    const res = await fetch(`/get_post/${post_id}`)
    const data = await res.json()
    if (data.success) {
        return data.post
    }
    return {}
}

