const socket = io();

const count = document.getElementById("count");

socket.on("countUpdate", count => {
	count.textContent = count;
});
