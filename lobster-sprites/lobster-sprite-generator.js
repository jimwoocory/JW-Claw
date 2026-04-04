
// 龙虾精灵图生成器
const LOBSTER_RED = '#ff6b6b';
const LOBSTER_DARK = '#cc5555';
const LOBSTER_LIGHT = '#ff8888';
const EYE_WHITE = '#ffffff';
const EYE_BLACK = '#333333';

// 绘制像素龙虾（基础版）
function drawLobster(ctx, x, y, scale = 1, frame = 0) {
    ctx.save();
    ctx.imageSmoothingEnabled = false;
    
    const s = scale;
    const wobble = Math.sin(frame * 0.3) * 2;
    
    // 身体
    ctx.fillStyle = LOBSTER_RED;
    drawPixelRect(ctx, x + 20 * s, y + 30 * s + wobble, 40 * s, 30 * s);
    
    // 身体阴影
    ctx.fillStyle = LOBSTER_DARK;
    drawPixelRect(ctx, x + 35 * s, y + 35 * s + wobble, 25 * s, 25 * s);
    
    // 身体高光
    ctx.fillStyle = LOBSTER_LIGHT;
    drawPixelRect(ctx, x + 22 * s, y + 32 * s + wobble, 15 * s, 10 * s);
    
    // 钳子（左）
    ctx.fillStyle = LOBSTER_RED;
    const leftClawOffset = Math.sin(frame * 0.2) * 3;
    drawPixelRect(ctx, x + 5 * s, y + 25 * s + wobble + leftClawOffset, 15 * s, 25 * s);
    
    // 钳子（右）
    const rightClawOffset = Math.sin(frame * 0.2 + Math.PI) * 3;
    drawPixelRect(ctx, x + 60 * s, y + 25 * s + wobble + rightClawOffset, 15 * s, 25 * s);
    
    // 眼睛（左）
    ctx.fillStyle = EYE_WHITE;
    drawPixelRect(ctx, x + 25 * s, y + 15 * s + wobble, 10 * s, 10 * s);
    ctx.fillStyle = EYE_BLACK;
    drawPixelRect(ctx, x + 28 * s, y + 18 * s + wobble, 4 * s, 4 * s);
    
    // 眼睛（右）
    ctx.fillStyle = EYE_WHITE;
    drawPixelRect(ctx, x + 45 * s, y + 15 * s + wobble, 10 * s, 10 * s);
    ctx.fillStyle = EYE_BLACK;
    drawPixelRect(ctx, x + 48 * s, y + 18 * s + wobble, 4 * s, 4 * s);
    
    // 腿
    ctx.fillStyle = LOBSTER_DARK;
    for (let i = 0; i < 4; i++) {
        const legWobble = Math.sin(frame * 0.4 + i * 0.5) * 2;
        drawPixelRect(ctx, x + 20 + i * 12 * s, y + 55 * s + wobble + legWobble, 6 * s, 12 * s);
    }
    
    ctx.restore();
}

// 绘制工作状态的龙虾（敲键盘）
function drawWorkingLobster(ctx, x, y, scale = 1, frame = 0) {
    ctx.save();
    ctx.imageSmoothingEnabled = false;
    
    const s = scale;
    const typingSpeed = 8;
    const keyFrame = Math.floor(frame % typingSpeed);
    const leftTyping = keyFrame < typingSpeed / 2;
    const rightTyping = keyFrame >= typingSpeed / 2;
    
    // 身体
    ctx.fillStyle = LOBSTER_RED;
    drawPixelRect(ctx, x + 30 * s, y + 20 * s, 50 * s, 40 * s);
    
    // 身体阴影
    ctx.fillStyle = LOBSTER_DARK;
    drawPixelRect(ctx, x + 45 * s, y + 25 * s, 35 * s, 35 * s);
    
    // 钳子（左 - 敲键盘）
    ctx.fillStyle = LOBSTER_RED;
    const leftY = leftTyping ? y + 50 * s : y + 45 * s;
    drawPixelRect(ctx, x + 10 * s, leftY, 20 * s, 30 * s);
    
    // 钳子（右 - 敲键盘）
    const rightY = rightTyping ? y + 50 * s : y + 45 * s;
    drawPixelRect(ctx, x + 80 * s, rightY, 20 * s, 30 * s);
    
    // 眼睛（专注状态）
    ctx.fillStyle = EYE_WHITE;
    drawPixelRect(ctx, x + 35 * s, y + 8 * s, 12 * s, 12 * s);
    drawPixelRect(ctx, x + 58 * s, y + 8 * s, 12 * s, 12 * s);
    ctx.fillStyle = EYE_BLACK;
    drawPixelRect(ctx, x + 38 * s, y + 12 * s, 6 * s, 6 * s);
    drawPixelRect(ctx, x + 61 * s, y + 12 * s, 6 * s, 6 * s);
    
    // 腿
    ctx.fillStyle = LOBSTER_DARK;
    for (let i = 0; i < 4; i++) {
        drawPixelRect(ctx, x + 35 + i * 12 * s, y + 55 * s, 6 * s, 15 * s);
    }
    
    ctx.restore();
}

// 绘制沙发休息状态的龙虾
function drawSofaLobster(ctx, x, y, scale = 1, frame = 0) {
    ctx.save();
    ctx.imageSmoothingEnabled = false;
    
    const s = scale;
    const relax = Math.sin(frame * 0.1) * 3;
    
    // 身体（瘫倒状态）
    ctx.fillStyle = LOBSTER_RED;
    drawPixelRect(ctx, x + 40 * s, y + 60 * s + relax, 80 * s, 50 * s);
    
    // 钳子（放松状态）
    ctx.fillStyle = LOBSTER_RED;
    drawPixelRect(ctx, x + 20 * s, y + 70 * s + relax, 25 * s, 40 * s);
    drawPixelRect(ctx, x + 115 * s, y + 70 * s + relax, 25 * s, 40 * s);
    
    // 眼睛（半睁状态）
    ctx.fillStyle = EYE_WHITE;
    drawPixelRect(ctx, x + 55 * s, y + 45 * s + relax, 15 * s, 10 * s);
    drawPixelRect(ctx, x + 90 * s, y + 45 * s + relax, 15 * s, 10 * s);
    ctx.fillStyle = EYE_BLACK;
    drawPixelRect(ctx, x + 60 * s, y + 48 * s + relax, 5 * s, 4 * s);
    drawPixelRect(ctx, x + 95 * s, y + 48 * s + relax, 5 * s, 4 * s);
    
    ctx.restore();
}

// 绘制 Bug 状态的龙虾（抓狂）
function drawBugLobster(ctx, x, y, scale = 1, frame = 0) {
    ctx.save();
    ctx.imageSmoothingEnabled = false;
    
    const s = scale;
    const shake = Math.sin(frame * 0.5) * 5;
    
    // 身体（摇晃）
    ctx.fillStyle = LOBSTER_RED;
    drawPixelRect(ctx, x + 25 * s + shake, y + 25 * s, 60 * s, 45 * s);
    
    // 钳子（疯狂挥舞）
    ctx.fillStyle = LOBSTER_RED;
    const leftAngle = Math.sin(frame * 0.6) * 10;
    const rightAngle = Math.sin(frame * 0.6 + Math.PI) * 10;
    drawPixelRect(ctx, x + 5 * s + shake, y + 15 * s + leftAngle, 20 * s, 35 * s);
    drawPixelRect(ctx, x + 85 * s + shake, y + 15 * s + rightAngle, 20 * s, 35 * s);
    
    // 眼睛（睁大惊恐）
    ctx.fillStyle = EYE_WHITE;
    drawPixelRect(ctx, x + 30 * s + shake, y + 10 * s, 18 * s, 18 * s);
    drawPixelRect(ctx, x + 62 * s + shake, y + 10 * s, 18 * s, 18 * s);
    ctx.fillStyle = EYE_BLACK;
    drawPixelRect(ctx, x + 35 * s + shake, y + 15 * s, 8 * s, 8 * s);
    drawPixelRect(ctx, x + 67 * s + shake, y + 15 * s, 8 * s, 8 * s);
    
    // 腿（乱蹬）
    ctx.fillStyle = LOBSTER_DARK;
    for (let i = 0; i < 4; i++) {
        const legKick = Math.sin(frame * 0.7 + i * 0.8) * 8;
        drawPixelRect(ctx, x + 30 + i * 14 * s + shake, y + 65 * s + legKick, 8 * s, 18 * s);
    }
    
    ctx.restore();
}

// 绘制像素矩形
function drawPixelRect(ctx, x, y, w, h) {
    ctx.fillRect(Math.floor(x), Math.floor(y), Math.floor(w), Math.floor(h));
}

// 生成待机动画精灵图（30帧，128x128）
function generateIdleSpriteSheet() {
    const canvas = document.getElementById('idle-canvas');
    const ctx = canvas.getContext('2d');
    ctx.clearRect(0, 0, canvas.width, canvas.height);
    
    for (let frame = 0; frame < 30; frame++) {
        drawLobster(ctx, frame * 128, 0, 1.5, frame);
    }
    
    return canvas;
}

// 生成工作动画精灵图（192帧，230x144）
function generateWorkingSpriteSheet() {
    const canvas = document.getElementById('working-canvas');
    const ctx = canvas.getContext('2d');
    ctx.clearRect(0, 0, canvas.width, canvas.height);
    
    for (let frame = 0; frame < 192; frame++) {
        drawWorkingLobster(ctx, frame * 230, 0, 1.2, frame);
    }
    
    return canvas;
}

// 生成沙发动画精灵图（48帧，256x256）
function generateSofaSpriteSheet() {
    const canvas = document.getElementById('sofa-canvas');
    const ctx = canvas.getContext('2d');
    ctx.clearRect(0, 0, canvas.width, canvas.height);
    
    for (let frame = 0; frame < 48; frame++) {
        drawSofaLobster(ctx, frame * 256, 0, 1, frame);
    }
    
    return canvas;
}

// 生成 Bug 动画精灵图（96帧，180x180）
function generateBugSpriteSheet() {
    const canvas = document.getElementById('bug-canvas');
    const ctx = canvas.getContext('2d');
    ctx.clearRect(0, 0, canvas.width, canvas.height);
    
    for (let frame = 0; frame < 96; frame++) {
        drawBugLobster(ctx, frame * 180, 0, 1, frame);
    }
    
    return canvas;
}

// 生成所有精灵图
function generateAllSprites() {
    console.log('正在生成龙虾精灵图...');
    
    generateIdleSpriteSheet();
    generateWorkingSpriteSheet();
    generateSofaSpriteSheet();
    generateBugSpriteSheet();
    
    console.log('精灵图生成完成！');
}

// 下载精灵图
function downloadSpriteSheet() {
    const idleCanvas = generateIdleSpriteSheet();
    const workingCanvas = generateWorkingSpriteSheet();
    const sofaCanvas = generateSofaSpriteSheet();
    const bugCanvas = generateBugSpriteSheet();
    
    // 下载待机动画
    downloadCanvas(idleCanvas, 'lobster-idle-spritesheet.png');
    
    // 下载工作动画
    downloadCanvas(workingCanvas, 'lobster-working-spritesheet.png');
    
    // 下载沙发动画
    downloadCanvas(sofaCanvas, 'lobster-sofa-spritesheet.png');
    
    // 下载 Bug 动画
    downloadCanvas(bugCanvas, 'lobster-bug-spritesheet.png');
}

// 下载单个 Canvas
function downloadCanvas(canvas, filename) {
    const link = document.createElement('a');
    link.download = filename;
    link.href = canvas.toDataURL('image/png');
    link.click();
}

// 页面加载后自动生成
window.onload = function() {
    generateAllSprites();
};
