from flask import Flask, request, jsonify, render_template_string
import requests
import json
import os
import uuid

app = Flask(__name__)

GROQ_API_KEY = os.getenv("GROQ_API_KEY")

CHAT_FILE = "chats.json"
MEMORY_FILE = "memory.json"


def load_json(file, default):

    try:
        with open(file, "r") as f:
            return json.load(f)

    except:
        return default


def save_json(file, data):

    with open(file, "w") as f:
        json.dump(data, f, indent=4)


HTML = """

<!DOCTYPE html>
<html>

<head>

<title>Ashley</title>

<style>

body{
    margin:0;
    background:#0f0f0f;
    color:white;
    font-family:Arial;
}

.center-screen{
    height:100vh;
    display:flex;
    justify-content:center;
    align-items:center;
    flex-direction:column;
    gap:20px;
}

.big-title{
    font-size:60px;
    font-weight:bold;
}

.main-btn{
    background:#2d5fff;
    border:none;
    color:white;
    padding:15px 40px;
    border-radius:15px;
    font-size:18px;
}

#menuPage,
#chatPage,
#memoryPage{
    display:none;
}

.topbar{
    background:#181818;
    padding:15px;
    display:flex;
    gap:10px;
}

button{
    background:#2a2a2a;
    color:white;
    border:none;
    padding:10px 15px;
    border-radius:12px;
}

.page-content{
    padding:20px;
}

.menu-grid{
    display:grid;
    grid-template-columns:1fr 1fr;
    gap:20px;
}

.card{
    background:#1c1c1c;
    padding:30px;
    border-radius:20px;
    font-size:22px;
}

.chat-layout{
    display:flex;
    height:90vh;
}

.sidebar{
    width:250px;
    background:#181818;
    overflow-y:auto;
    padding:10px;
}

.chat-item{
    background:#222;
    padding:10px;
    border-radius:10px;
    margin-bottom:10px;
    cursor:pointer;
}

.chat-main{
    flex:1;
    display:flex;
    flex-direction:column;
    padding:15px;
}

#messages{
    flex:1;
    overflow-y:auto;
    background:#181818;
    padding:10px;
    border-radius:15px;
}

.user{
    background:#2d5fff;
    padding:10px;
    border-radius:12px;
    margin:10px 0;
    max-width:70%;
    margin-left:auto;
}

.bot{
    background:#2b2b2b;
    padding:10px;
    border-radius:12px;
    margin:10px 0;
    max-width:70%;
}

.input-area{
    display:flex;
    gap:10px;
    margin-top:10px;
}

input{
    flex:1;
    padding:12px;
    border:none;
    border-radius:12px;
    background:#222;
    color:white;
}

.memory-item{
    background:#1c1c1c;
    padding:15px;
    border-radius:15px;
    margin-bottom:15px;
}

.memory-title{
    font-size:20px;
    margin-bottom:10px;
}

</style>

</head>

<body>

<div id="startPage" class="center-screen">

    <div class="big-title">
        Ashley
    </div>

    <button class="main-btn" onclick="openMenu()">
        Entrar
    </button>

</div>

<div id="menuPage">

    <div class="topbar">

        <button onclick="backToStart()">
            Voltar
        </button>

    </div>

    <div class="page-content">

        <h1>Menu Principal</h1>

        <div class="menu-grid">

            <div class="card" onclick="openChats()">
                Chats
            </div>

            <div class="card" onclick="openMemory()">
                Memórias
            </div>

        </div>

    </div>

</div>

<div id="chatPage">

    <div class="topbar">

        <button onclick="backToMenu()">
            Voltar
        </button>

        <button onclick="newChat()">
            Novo Chat
        </button>

    </div>

    <div class="chat-layout">

        <div class="sidebar" id="chatSidebar">

        </div>

        <div class="chat-main">

            <div id="messages"></div>

            <div class="input-area">

                <input
                    type="text"
                    id="messageInput"
                    placeholder="Digite..."
                >

                <button onclick="sendMessage()">
                    Enviar
                </button>

            </div>

        </div>

    </div>

</div>

<div id="memoryPage">

    <div class="topbar">

        <button onclick="backToMenu()">
            Voltar
        </button>

    </div>

    <div class="page-content">

        <h1>Memórias</h1>

        {% for category, items in memories.items() %}

        <div class="memory-item">

            <div class="memory-title">
                {{ category }}
            </div>

            {% for item in items %}

                <div>
                    - {{ item }}
                </div>

            {% endfor %}

        </div>

        {% endfor %}

    </div>

</div>

<script>

let currentChat = null;

function hideAll(){

    document.getElementById("startPage").style.display = "none";
    document.getElementById("menuPage").style.display = "none";
    document.getElementById("chatPage").style.display = "none";
    document.getElementById("memoryPage").style.display = "none";
}

function openMenu(){

    hideAll();

    document.getElementById("menuPage").style.display = "block";
}

function backToStart(){

    hideAll();

    document.getElementById("startPage").style.display = "flex";
}

function backToMenu(){

    hideAll();

    document.getElementById("menuPage").style.display = "block";
}

function openChats(){

    hideAll();

    document.getElementById("chatPage").style.display = "block";

    loadChats();
}

function openMemory(){

    hideAll();

    document.getElementById("memoryPage").style.display = "block";
}

async function loadChats(){

    let response = await fetch("/get_chats");

    let chats = await response.json();

    let sidebar = document.getElementById("chatSidebar");

    sidebar.innerHTML = "";

    chats.forEach(chat => {

        sidebar.innerHTML += `
            <div class="chat-item" onclick="openChat('${chat.id}')">
                ${chat.name}
            </div>
        `;
    });
}

async function newChat(){

    let response = await fetch("/new_chat",{
        method:"POST"
    });

    let data = await response.json();

    currentChat = data.chat_id;

    document.getElementById("messages").innerHTML = "";

    loadChats();
}

async function openChat(chatId){

    currentChat = chatId;

    let response = await fetch(`/load_chat/${chatId}`);

    let data = await response.json();

    let messages = document.getElementById("messages");

    messages.innerHTML = "";

    data.messages.forEach(msg => {

        if(msg.role === "user"){

            messages.innerHTML += `
                <div class="user">${msg.content}</div>
            `;
        }

        else{

            messages.innerHTML += `
                <div class="bot">${msg.content}</div>
            `;
        }
    });
}

async function sendMessage(){

    if(!currentChat){

        await newChat();
    }

    let input = document.getElementById("messageInput");

    let text = input.value.trim();

    if(text === "") return;

    let messages = document.getElementById("messages");

    messages.innerHTML += `
        <div class="user">${text}</div>
    `;

    input.value = "";

    let response = await fetch("/chat",{

        method:"POST",

        headers:{
            "Content-Type":"application/json"
        },

        body:JSON.stringify({
            message:text,
            chat_id:currentChat
        })
    });

    let data = await response.json();

    messages.innerHTML += `
        <div class="bot">${data.response}</div>
    `;

    messages.scrollTop = messages.scrollHeight;

    loadChats();
}

document.addEventListener("keypress", function(event){

    if(event.key === "Enter"){

        sendMessage();
    }
});

</script>

</body>
</html>

"""


@app.route("/")
def home():

    memories = load_json(MEMORY_FILE, {

        "Sobre mim":[
            "Ainda vazio"
        ],

        "Gostos":[
            "Ainda vazio"
        ],

        "Coisas interessantes":[
            "Ainda vazio"
        ]
    })

    return render_template_string(
        HTML,
        memories=memories
    )


@app.route("/get_chats")
def get_chats():

    chats = load_json(CHAT_FILE, {})

    result = []

    for chat_id, data in chats.items():

        result.append({
            "id":chat_id,
            "name":data["name"]
        })

    return jsonify(result)


@app.route("/new_chat", methods=["POST"])
def new_chat():

    chats = load_json(CHAT_FILE, {})

    chat_id = str(uuid.uuid4())

    chats[chat_id] = {
        "name":"Novo Chat",
        "messages":[]
    }

    save_json(CHAT_FILE, chats)

    return jsonify({
        "chat_id":chat_id
    })


@app.route("/load_chat/<chat_id>")
def load_chat(chat_id):

    chats = load_json(CHAT_FILE, {})

    return jsonify(chats.get(chat_id, {
        "messages":[]
    }))


@app.route("/chat", methods=["POST"])
def chat():

    data = request.json

    user_message = data["message"]
    chat_id = data["chat_id"]

    chats = load_json(CHAT_FILE, {})

    if chat_id not in chats:

        chats[chat_id] = {
            "name":"Novo Chat",
            "messages":[]
        }

    chats[chat_id]["messages"].append({
        "role":"user",
        "content":user_message
    })

    if chats[chat_id]["name"] == "Novo Chat":

        chats[chat_id]["name"] = user_message[:30]

    headers = {
        "Authorization": f"Bearer {GROQ_API_KEY}",
        "Content-Type":"application/json"
    }

    payload = {
        "model":"llama-3.3-70b-versatile",
        "messages":[
            {
                "role":"system",
                "content":"Você é Ashley, uma IA acolhedora, amigável e artística."
            },
            {
                "role":"user",
                "content":user_message
            }
        ]
    }

    try:

        response = requests.post(
            "https://api.groq.com/openai/v1/chat/completions",
            headers=headers,
            json=payload
        )

        result = response.json()

        print(result)

        if "choices" not in result:

            error_message = result.get(
                "error",
                {}
            ).get(
                "message",
                str(result)
            )

            return jsonify({
                "response": f"Erro da API: {error_message}"
            })

        reply = result["choices"][0]["message"]["content"]

    except Exception as e:

        return jsonify({
            "response": f"Erro interno: {str(e)}"
        })

    chats[chat_id]["messages"].append({
        "role":"assistant",
        "content":reply
    })

    save_json(CHAT_FILE, chats)

    return jsonify({
        "response":reply
    })


if __name__ == "__main__":

    app.run(
        host="0.0.0.0",
        port=5000
    )
