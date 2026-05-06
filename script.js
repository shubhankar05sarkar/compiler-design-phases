function colorLexical(tokens) {
    return tokens.map(t => {
        if (t.includes("Keyword"))
            return `<span class="keyword">${t}</span>`;
        if (t.includes("Identifier"))
            return `<span class="identifier">${t}</span>`;
        if (t.includes("Operator"))
            return `<span class="operator">${t}</span>`;
        if (t.includes("Integer") || t.includes("Float"))
            return `<span class="number">${t}</span>`;
        return t;
    }).join("<br>");
}

function toggle(el) {
    const pre = el.nextElementSibling;
    pre.classList.toggle("hidden");
}

function startLoadingAnimation(btn) {
    let dots = 0;
    return setInterval(() => {
        dots = (dots + 1) % 4;
        btn.innerText = "⏳ Running" + ".".repeat(dots);
    }, 400);
}

async function run() {
    const btn = document.getElementById("runBtn");
    const code = document.getElementById("code").value;

    btn.disabled = true;

    const loader = startLoadingAnimation(btn);

    try {
        const response = await fetch("http://127.0.0.1:5000/process", {
            method: "POST",
            headers: {"Content-Type": "application/json"},
            body: JSON.stringify({ code })
        });

        const data = await response.json();

        await new Promise(resolve => setTimeout(resolve, 2000));

        document.getElementById("lexical").innerHTML =
            colorLexical(data.lexical);

        document.getElementById("syntax").innerText = data.syntax;
        document.getElementById("semantic").innerText = data.semantic;
        document.getElementById("intermediate").innerText = data.intermediate;
        document.getElementById("optimization").innerText = data.optimization;
        document.getElementById("codegen").innerText = data.codegen;

    } catch (err) {
        alert("Error: " + err);
    }

    clearInterval(loader);

    btn.innerText = "Analyze Code";
    btn.disabled = false;
}