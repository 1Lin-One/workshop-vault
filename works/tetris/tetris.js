"use strict";
/* 俄罗斯方块：10x20 棋盘，原生 JS，无依赖。 */
(function () {
  var COLS = 10, ROWS = 20, CELL = 30;
  var COLORS = {
    I: "#22c7d6", O: "#f5c542", T: "#b06ee8",
    S: "#4ecb71", Z: "#ef5b5b", J: "#4f7de0", L: "#f08a3c"
  };
  var SHAPES = {
    I: [[0,0,0,0],[1,1,1,1],[0,0,0,0],[0,0,0,0]],
    O: [[1,1],[1,1]],
    T: [[0,1,0],[1,1,1],[0,0,0]],
    S: [[0,1,1],[1,1,0],[0,0,0]],
    Z: [[1,1,0],[0,1,1],[0,0,0]],
    J: [[1,0,0],[1,1,1],[0,0,0]],
    L: [[0,0,1],[1,1,1],[0,0,0]]
  };
  var TYPES = Object.keys(SHAPES);
  var SCORES = [0, 100, 300, 500, 800];

  var boardEl = document.getElementById("board");
  var ctx = boardEl.getContext("2d");
  var nextEl = document.getElementById("next");
  var nctx = nextEl.getContext("2d");
  var scoreEl = document.getElementById("score");
  var bestEl = document.getElementById("best");
  var linesEl = document.getElementById("lines");
  var levelEl = document.getElementById("level");
  var overlay = document.getElementById("overlay");
  var overlayText = document.getElementById("overlay-text");
  var overlayButton = document.getElementById("overlay-button");

  var grid, current, nextType, score, lines, level, best;
  var running = false, paused = false, over = false;
  var dropTimer = null, bag = [];

  try { best = parseInt(localStorage.getItem("tetris_best") || "0", 10) || 0; }
  catch (e) { best = 0; }

  function refillBag() {
    bag = TYPES.slice();
    for (var i = bag.length - 1; i > 0; i--) {
      var j = Math.floor(Math.random() * (i + 1));
      var t = bag[i]; bag[i] = bag[j]; bag[j] = t;
    }
  }
  function drawType() {
    if (!bag.length) refillBag();
    return bag.pop();
  }
  function makePiece(type) {
    return {
      type: type,
      shape: SHAPES[type].map(function (row) { return row.slice(); }),
      x: Math.floor((COLS - SHAPES[type][0].length) / 2),
      y: type === "I" ? -1 : 0
    };
  }
  function collides(piece, dx, dy, shape) {
    var s = shape || piece.shape;
    for (var r = 0; r < s.length; r++) {
      for (var c = 0; c < s[r].length; c++) {
        if (!s[r][c]) continue;
        var nx = piece.x + c + dx, ny = piece.y + r + dy;
        if (nx < 0 || nx >= COLS || ny >= ROWS) return true;
        if (ny >= 0 && grid[ny][nx]) return true;
      }
    }
    return false;
  }
  function rotateShape(shape) {
    var n = shape.length, out = [];
    for (var r = 0; r < n; r++) {
      out.push([]);
      for (var c = 0; c < n; c++) out[r].push(shape[n - 1 - c][r]);
    }
    return out;
  }
  function rotate() {
    if (!running || paused || over) return;
    var rotated = rotateShape(current.shape);
    var kicks = [0, -1, 1, -2, 2];
    for (var i = 0; i < kicks.length; i++) {
      if (!collides(current, kicks[i], 0, rotated)) {
        current.x += kicks[i];
        current.shape = rotated;
        draw();
        return;
      }
    }
  }
  function move(dx) {
    if (!running || paused || over) return;
    if (!collides(current, dx, 0)) { current.x += dx; draw(); }
  }
  function softDrop() {
    if (!running || paused || over) return;
    if (!collides(current, 0, 1)) { current.y++; score += 1; }
    else lockPiece();
    updateStats(); draw();
  }
  function hardDrop() {
    if (!running || paused || over) return;
    var dist = 0;
    while (!collides(current, 0, 1)) { current.y++; dist++; }
    score += dist * 2;
    lockPiece();
    updateStats(); draw();
  }
  function lockPiece() {
    var s = current.shape;
    for (var r = 0; r < s.length; r++) {
      for (var c = 0; c < s[r].length; c++) {
        if (!s[r][c]) continue;
        var y = current.y + r, x = current.x + c;
        if (y < 0) { gameOver(); return; }
        grid[y][x] = current.type;
      }
    }
    clearLines();
    spawn();
  }
  function clearLines() {
    var cleared = 0;
    for (var r = ROWS - 1; r >= 0; r--) {
      var full = true;
      for (var c = 0; c < COLS; c++) if (!grid[r][c]) { full = false; break; }
      if (full) {
        grid.splice(r, 1);
        grid.unshift(new Array(COLS).fill(null));
        cleared++; r++;
      }
    }
    if (cleared) {
      lines += cleared;
      score += SCORES[cleared] * level;
      var newLevel = Math.floor(lines / 10) + 1;
      if (newLevel !== level) { level = newLevel; restartTimer(); }
    }
  }
  function spawn() {
    current = makePiece(nextType);
    nextType = drawType();
    drawNext();
    if (collides(current, 0, 0)) gameOver();
  }
  function intervalMs() { return Math.max(80, 800 - (level - 1) * 70); }
  function restartTimer() {
    if (dropTimer) clearInterval(dropTimer);
    dropTimer = setInterval(function () {
      if (!paused && !over) softDropTick();
    }, intervalMs());
  }
  function softDropTick() {
    if (!collides(current, 0, 1)) { current.y++; }
    else lockPiece();
    updateStats(); draw();
  }
  function gameOver() {
    over = true; running = false;
    if (dropTimer) clearInterval(dropTimer);
    if (score > best) {
      best = score;
      try { localStorage.setItem("tetris_best", String(best)); } catch (e) {}
    }
    updateStats();
    showOverlay("游戏结束 · 得分 " + score, "再来一局");
    draw();
  }
  function start() {
    grid = [];
    for (var r = 0; r < ROWS; r++) grid.push(new Array(COLS).fill(null));
    bag = []; score = 0; lines = 0; level = 1;
    running = true; paused = false; over = false;
    nextType = drawType();
    spawn();
    hideOverlay();
    restartTimer();
    updateStats(); draw();
  }
  function togglePause() {
    if (!running || over) return;
    paused = !paused;
    if (paused) showOverlay("已暂停", "继续");
    else hideOverlay();
    draw();
  }
  function showOverlay(text, buttonText) {
    overlayText.textContent = text;
    overlayButton.textContent = buttonText;
    overlay.classList.remove("hidden");
  }
  function hideOverlay() { overlay.classList.add("hidden"); }
  function updateStats() {
    scoreEl.textContent = score;
    bestEl.textContent = Math.max(best, score);
    linesEl.textContent = lines;
    levelEl.textContent = level;
  }
  function drawCell(context, x, y, size, color) {
    context.fillStyle = color;
    context.fillRect(x * size + 1, y * size + 1, size - 2, size - 2);
  }
  function draw() {
    ctx.clearRect(0, 0, boardEl.width, boardEl.height);
    ctx.strokeStyle = "rgba(255,255,255,0.06)";
    for (var gx = 1; gx < COLS; gx++) {
      ctx.beginPath(); ctx.moveTo(gx * CELL, 0); ctx.lineTo(gx * CELL, ROWS * CELL); ctx.stroke();
    }
    for (var gy = 1; gy < ROWS; gy++) {
      ctx.beginPath(); ctx.moveTo(0, gy * CELL); ctx.lineTo(COLS * CELL, gy * CELL); ctx.stroke();
    }
    if (!grid) return;
    for (var r = 0; r < ROWS; r++)
      for (var c = 0; c < COLS; c++)
        if (grid[r][c]) drawCell(ctx, c, r, CELL, COLORS[grid[r][c]]);
    if (current && !over) {
      // 落点影子
      var ghostY = current.y;
      while (!collides(current, 0, ghostY - current.y + 1)) ghostY++;
      ctx.globalAlpha = 0.25;
      paintPiece(ctx, current, ghostY, CELL);
      ctx.globalAlpha = 1;
      paintPiece(ctx, current, current.y, CELL);
    }
  }
  function paintPiece(context, piece, atY, size) {
    var s = piece.shape;
    for (var r = 0; r < s.length; r++)
      for (var c = 0; c < s[r].length; c++)
        if (s[r][c] && atY + r >= 0) drawCell(context, piece.x + c, atY + r, size, COLORS[piece.type]);
  }
  function drawNext() {
    nctx.clearRect(0, 0, nextEl.width, nextEl.height);
    if (!nextType) return;
    var s = SHAPES[nextType], size = 24;
    var w = s[0].length * size, h = s.length * size;
    var ox = (nextEl.width - w) / 2, oy = (nextEl.height - h) / 2;
    nctx.fillStyle = COLORS[nextType];
    for (var r = 0; r < s.length; r++)
      for (var c = 0; c < s[r].length; c++)
        if (s[r][c]) nctx.fillRect(ox + c * size + 1, oy + r * size + 1, size - 2, size - 2);
  }

  document.getElementById("start").addEventListener("click", start);
  document.getElementById("pause").addEventListener("click", togglePause);
  overlayButton.addEventListener("click", function () {
    if (over || !running) start();
    else togglePause();
  });
  var touchBtns = document.querySelectorAll(".touch button");
  for (var i = 0; i < touchBtns.length; i++) {
    touchBtns[i].addEventListener("click", function () {
      var a = this.getAttribute("data-action");
      if (a === "left") move(-1);
      else if (a === "right") move(1);
      else if (a === "rotate") rotate();
      else if (a === "down") softDrop();
      else if (a === "drop") hardDrop();
    });
  }
  document.addEventListener("keydown", function (e) {
    var k = e.key;
    if (k === "Enter" && (!running || over)) { start(); return; }
    if (k === "p" || k === "P") { togglePause(); return; }
    if (!running) return;
    if (k === "ArrowLeft" || k === "a" || k === "A") { move(-1); e.preventDefault(); }
    else if (k === "ArrowRight" || k === "d" || k === "D") { move(1); e.preventDefault(); }
    else if (k === "ArrowDown" || k === "s" || k === "S") { softDrop(); e.preventDefault(); }
    else if (k === "ArrowUp" || k === "x" || k === "X" || k === "w" || k === "W") { rotate(); e.preventDefault(); }
    else if (k === " ") { hardDrop(); e.preventDefault(); }
  });

  // 初始画面：空棋盘 + 开始提示
  grid = [];
  for (var r2 = 0; r2 < ROWS; r2++) grid.push(new Array(COLS).fill(null));
  score = 0; lines = 0; level = 1;
  updateStats();
  showOverlay("俄罗斯方块", "开始游戏");
  draw();
})();
