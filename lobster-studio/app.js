
const room = document.querySelector('.room');
const lobster = document.getElementById('lobster');
const statusBadge = document.getElementById('statusBadge');
const currentState = document.getElementById('currentState');
const taskCount = document.getElementById('taskCount');
const uptime = document.getElementById('uptime');

let currentTaskCount = 0;
let startTime = Date.now();

let currentStatus = 'relax';

function setStatus(status) {
    currentStatus = status;
    room.classList.remove('state-relax', 'state-work', 'state-bug');
    room.classList.add(`state-${status}`);
    
    switch(status) {
        case 'relax':
            statusBadge.textContent = '休息中';
            statusBadge.style.background = '#ff00aa';
            currentState.textContent = '摸鱼中 🛋️';
            break;
        case 'work':
            statusBadge.textContent = '工作中';
            statusBadge.style.background = '#00ff9d';
            currentState.textContent = '认真工作 💻';
            break;
        case 'bug':
            statusBadge.textContent = '遇到问题';
            statusBadge.style.background = '#ff6b6b';
            currentState.textContent = '遇到 Bug 🐛';
            break;
    }
}

function updateUptime() {
    const elapsed = Math.floor((Date.now() - startTime) / 1000);
    const hours = Math.floor(elapsed / 3600).toString().padStart(2, '0');
    const minutes = Math.floor((elapsed % 3600) / 60).toString().padStart(2, '0');
    const seconds = (elapsed % 60).toString().padStart(2, '0');
    uptime.textContent = `${hours}:${minutes}:${seconds}`;
}

function addTask() {
    currentTaskCount++;
    taskCount.textContent = currentTaskCount;
}

document.getElementById('btnWork').addEventListener('click', () =&gt; {
    setStatus('work');
    addTask();
});

document.getElementById('btnRelax').addEventListener('click', () =&gt; {
    setStatus('relax');
});

document.getElementById('btnBug').addEventListener('click', () =&gt; {
    setStatus('bug');
});

setStatus('relax');
setInterval(updateUptime, 1000);

console.log('🦞 龙虾工作室已启动！');
