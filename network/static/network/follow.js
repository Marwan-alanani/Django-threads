const username = window.location.pathname.split('/')[2]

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
    const follow_button = this.document.querySelector('#follow_button')
    follow_button.onclick = (e) => follow_unfollow(follow_button, username)
})

async function follow_unfollow(follow_button, username) {
    const res = await fetch(`/follow?user=${username}`, {
        method: 'POST',
        credentials: 'include',
        headers: {
            "X-CSRFToken": getCookie('csrftoken'),
        },
        body: JSON.stringify({
            'username': username
        })
    })
    const data = await res.json()
    if (data.success) {
        if (data.following) {
            follow_button.innerHTML = 'Unfollow'
            follow_button.className = 'btn btn-secondary m-2 p-2';
        }
        else {
            follow_button.innerHTML = 'Follow'
            follow_button.className = 'btn btn-primary m-2 p-2';
        }
        document.querySelector('#followers_count').innerHTML = await get_followers(username)
    }
}

async function get_followers(username) {
    const res = await fetch(`/get_followers/${username}`)
    const data = await res.json()
    if (data.success) {
        return data.followers
    }
    return 'Unable to get followers at the moment'
}


