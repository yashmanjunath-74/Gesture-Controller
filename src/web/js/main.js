
//user clicked button
document.getElementById("userInputButton").addEventListener("click", getUserInput, false);
//user pressed enter '13'
document.getElementById("userInput").addEventListener("keyup", function (event) {
    if (event.keyCode === 13) {
        //cancel the default action
        event.preventDefault();
        //process event
        getUserInput();
    }
});

eel.expose(addUserMsg);
eel.expose(addAppMsg);


function addUserMsg(msg) {
    let element = document.getElementById("messages");
    let div = document.createElement("div");
    div.className = "user-msg";
    div.innerHTML = msg;
    element.appendChild(div);
    element.scrollTop = element.scrollHeight;
}

function addAppMsg(msg) {
    let element = document.getElementById("messages");
    let div = document.createElement("div");
    div.className = "app-msg";
    div.innerHTML = msg;
    element.appendChild(div);
    element.scrollTop = element.scrollHeight;
}

function getUserInput() {
    let element = document.getElementById("userInput");
    let msg = element.value;
    if (msg.trim().length !== 0) {
        element.value = "";
        addUserMsg(msg); // Show immediately
        eel.getUserInput(msg);
    }
}