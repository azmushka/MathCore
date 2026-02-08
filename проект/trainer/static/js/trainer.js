function initTrainerPage(config) {
    const tasks = config.tasks || [];
    const total = config.total || tasks.length;
    const level = config.level;

    if (!tasks.length) {
        console.error("No tasks provided");
        return;
    }
    
    console.log("Initializing trainer with", tasks.length, "tasks");
    console.log("Tasks data:", tasks);

    const expressionEl = document.getElementById("expression");
    const feedbackEl = document.getElementById("feedback");
    const progressBar = document.getElementById("progress-bar");
    const progressText = document.getElementById("progress-text");
    const taskNumber = document.getElementById("task-number");
    const resultForm = document.getElementById("result-form");
    const payloadInput = document.getElementById("result-payload");
    const optionA = document.getElementById("option-a");
    const optionB = document.getElementById("option-b");
    const optionC = document.getElementById("option-c");
    const answerCards = document.querySelectorAll(".answer-card");

    let current = 0;
    let correct = 0;
    let records = [];
    let trainingStart = performance.now();
    let taskStart = trainingStart;
    let currentOptions = [];

    function generateOptions(correctAnswer) {
        const options = [correctAnswer];
        while (options.length < 3) {
            const wrong = correctAnswer + Math.floor(Math.random() * 20) - 10;
            if (wrong !== correctAnswer && wrong >= 0 && !options.includes(wrong)) {
                options.push(wrong);
            }
        }
        // Перемешиваем варианты
        for (let i = options.length - 1; i > 0; i--) {
            const j = Math.floor(Math.random() * (i + 1));
            [options[i], options[j]] = [options[j], options[i]];
        }
        return options;
    }

    function renderTask() {
        if (current >= tasks.length) {
            finish();
            return;
        }
        const task = tasks[current];
        if (!task || !task.expression) {
            console.error("Invalid task:", task);
            return;
        }
        
        console.log("Rendering task:", task);
        
        // Отображаем выражение
        if (expressionEl) {
            expressionEl.textContent = task.expression;
        }
        
        // Генерируем варианты ответов
        const correctAnswer = Number(task.answer);
        currentOptions = generateOptions(correctAnswer);
        
        // Заполняем карточки ответов
        optionA.textContent = currentOptions[0];
        optionB.textContent = currentOptions[1];
        optionC.textContent = currentOptions[2];
        
        // Обновляем прогресс
        if (taskNumber) taskNumber.textContent = current + 1;
        if (progressText) progressText.textContent = `${current + 1}/${total}`;
        const progressPercent = ((current) / total) * 100;
        if (progressBar) {
            progressBar.style.setProperty('--progress', progressPercent + '%');
        }
        
        // Сбрасываем состояние
        feedbackEl.textContent = "";
        feedbackEl.className = "feedback";
        answerCards.forEach(card => {
            card.classList.remove("selected", "correct", "wrong");
        });
        
        taskStart = performance.now();
    }

    function finish() {
        progressBar.style.width = "100%";
        const totalTime = ((performance.now() - trainingStart) / 1000).toFixed(1);
        const accuracy = Math.round((correct / total) * 100);
        payloadInput.value = JSON.stringify({
            level,
            total,
            correct,
            accuracy,
            total_time: Number(totalTime),
            details: records,
        });
        resultForm.submit();
    }

    // Обработка клика по карточке ответа
    answerCards.forEach(card => {
        card.addEventListener("click", function() {
            if (card.classList.contains("selected")) return;
            
            const option = card.dataset.option;
            const selectedValue = Number(card.querySelector(".option-value").textContent);
            const task = tasks[current];
            const rightAnswer = Number(task.answer);
            const elapsed = ((performance.now() - taskStart) / 1000).toFixed(1);
            const isCorrect = selectedValue === rightAnswer;

            // Отмечаем выбранную карточку
            card.classList.add("selected");
            
            // Показываем правильный ответ
            answerCards.forEach(c => {
                const val = Number(c.querySelector(".option-value").textContent);
                if (val === rightAnswer) {
                    c.classList.add("correct");
                } else if (c === card && !isCorrect) {
                    c.classList.add("wrong");
                }
            });

            if (isCorrect) {
                correct += 1;
                feedbackEl.textContent = "Верно!";
                feedbackEl.className = "feedback ok";
            } else {
                feedbackEl.textContent = `Неверно. Правильный ответ: ${rightAnswer}`;
                feedbackEl.className = "feedback bad";
            }

            records.push({
                expression: task.expression,
                right_answer: rightAnswer,
                user_answer: selectedValue,
                correct: isCorrect,
                time: Number(elapsed),
            });

            current += 1;
            if (current >= total) {
                setTimeout(finish, 1500);
            } else {
                setTimeout(renderTask, 1500);
            }
        });
    });

    renderTask();
}

function showExitModal() {
    document.getElementById("exit-modal").classList.remove("hidden");
}

function closeExitModal() {
    document.getElementById("exit-modal").classList.add("hidden");
}

function confirmExit() {
    window.location.href = "/";
}
