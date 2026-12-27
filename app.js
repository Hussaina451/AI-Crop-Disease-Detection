
const input = document.getElementById('image');
const preview = document.getElementById('preview');
const result = document.getElementById('result');

let url;

input.onchange = () => {
    if (url) URL.revokeObjectURL(url);

    if (input.files[0]) {
        url = URL.createObjectURL(input.files[0]);
        preview.src = url;
        preview.hidden = false;
    } else {
        preview.hidden = true;
    }

    result.innerHTML = '';
};

document.getElementById('form').onsubmit = async e => {
    e.preventDefault();

    if (!input.files[0]) {
        result.textContent = 'Please select a leaf image.';
        return;
    }

    const data = new FormData();
    data.append('image', input.files[0]);

    result.innerHTML = '<h2>🔍 Analyzing Leaf Image...</h2><p>Please wait while our AI model checks the leaf.</p>';

    try {
        const r = await fetch('/predict', {
            method: 'POST',
            body: data
        });

        const j = await r.json();

        if (!r.ok) {
            throw Error(j.error || 'Prediction failed.');
        }

        let tips = '';

        if (j.disease === 'Uncertain') {
            tips = `
                <h3>⚠️ Result is Uncertain</h3>
                <p>Please upload a clearer leaf image.</p>
                <p>Consult an agriculture expert for confirmation.</p>
            `;
        } else if (j.disease.includes('Early_blight')) {
            tips = `
                <h3>🌿 About Early Blight</h3>
                <p>Early blight is a fungal disease that commonly affects tomato leaves.</p>
                <h3>🔎 Common Symptoms</h3>
                <ul>
                    <li>Brown spots on leaves.</li>
                    <li>Yellowing around affected areas.</li>
                    <li>Older leaves may dry and fall.</li>
                </ul>
                <h3>💡 Prevention Tips</h3>
                <ul>
                    <li>Remove affected plant leaves carefully.</li>
                    <li>Avoid watering directly over leaves.</li>
                    <li>Maintain proper spacing between plants.</li>
                    <li>Consult an agriculture expert before treatment.</li>
                </ul>
            `;
        } else {
            tips = `
                <h3>💡 Guidance</h3>
                <p>Check the crop regularly for visible symptoms.</p>
                <p>Consult a local agriculture expert for disease-specific treatment advice.</p>
            `;
        }

        result.innerHTML = `
            <div class="result-card">
                <h2>🌱 AI Detection Result</h2>
                <h3>Detected Disease</h3>
                <h2>${j.disease.replaceAll('_', ' ')}</h2>
                <p><strong>Confidence:</strong> ${j.confidence}%</p>
                <div class="confidence-bar">
                    <div style="width:${Math.min(100, Math.max(0, Number(j.confidence)))}%"></div>
                </div>
                ${tips}
                <p class="expert-note">⚠️ ${j.guidance}</p>
            </div>
        `;

    } catch (e) {
        result.textContent = e.message;
    }
};
