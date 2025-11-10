const fileInput = document.getElementById("pdf_file");
const fileNameDisplay = document.getElementById("file-name");

fileInput.addEventListener("change", (event) => {
  const file = event.target.files[0];
  if (file) {
    const fileName = file.name;
    const extension = fileName.substring(fileName.lastIndexOf('.')).toLowerCase();

    if (extension === '.pdf') {
        fileNameDisplay.classList.remove('error-message');
        fileNameDisplay.textContent = fileName;
    } else {
        fileNameDisplay.textContent = "Error: Please upload a file with the .pdf extension.";
        fileNameDisplay.classList.add('error-message');
        fileInput.value = '';
    }
  }
});

document.getElementById('uploadForm').addEventListener('submit', function (e) {
    e.preventDefault();
    const fileInput = document.getElementById('pdf_file');
    const resultDiv = document.getElementById('result');

    if (fileInput.files.length === 0) {
        resultDiv.innerHTML = "<p style='color:red;'>Please select a PDF file.</p>";
        return;
    }

    const file = fileInput.files[0];
    if (file.type !== "application/pdf") {
        resultDiv.innerHTML = "<p style='color:red;'>Only PDF files are allowed.</p>";
        return;
    }

    const formData = new FormData();
    formData.append('receipt', file);

    // Send via AJAX (fetch)
    fetch('/upload', {
        method: 'POST',
        headers: {
            'X-CSRFToken': csrftoken
        },
        body: formData
    })
        .then(response => response.json())
        .then(data => {
            if (data.error) {
                resultDiv.innerHTML = `<p style='color:red;'>${data.error}</p>`;
            } else {
                resultDiv.innerHTML = `
                    <p style='color:green;'>${data.message}</p>
                    <p><a href="${data.file_url}" target="_blank">📄 View Uploaded PDF</a></p>
                `;
                document.getElementById('uploadForm').reset();
                fileNameDisplay.textContent = "No file selected.";
                loadReceipts();
            }
        })
        .catch(err => {
            resultDiv.innerHTML = "<p style='color:red;'>Upload failed. Try again.</p>";
            console.error(err);
        });
});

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
const csrftoken = getCookie('csrftoken');

function loadReceipts() {
    const container = document.getElementById('receiptsContainer');
    container.innerHTML = "<p>Loading receipts...</p>";

    fetch('/receipt_files')
        .then(res => res.json())
        .then(data => {
            const receipts = data.receipts;

            if (receipts.length === 0) {
                container.innerHTML = "<p>No receipts uploaded yet.</p>";
                return;
            }

            // Build HTML
            let html = `<table border="1" cellpadding="6" cellspacing="0" style="margin:auto;">
                <tr>
                    <th>ID</th>
                    <th>File Name</th>
                    <th>Status</th>
                    <th>Uploaded</th>
                    <th>View</th>
                    <th>Action</th>
                </tr>`;

            receipts.forEach(r => {
                html += `
                    <tr>
                        <td>${r.id}</td>
                        <td>${r.file_name}</td>
                        <td>
                            ${r.is_valid 
                                ? "<span style='color:green;'>Valid</span>" 
                                : "<span style='color:red;'>Invalid</span>"}
                        </td>
                        <td>${r.created_at}</td>
                        <td>
                            ${r.file_url 
                                ? `<a href="${r.file_url}" target="_blank">Open</a>` 
                                : "—"}
                        </td>
                        <td>
                            <button onclick="validateReceipt(${r.id})">
                                🔍 Validate
                            </button>
                            <button onclick="processReceipt(${r.id})">
                            ⚙️ Process
                            </button>
                        </td>
                    </tr>
                `;
            });

            html += `</table>`;
            container.innerHTML = html;
        })
        .catch(err => {
            console.error('Error fetching receipts:', err);
            container.innerHTML = "<p style='color:red;'>Failed to load receipts.</p>";
        });
}

loadReceipts();

function validateReceipt(id) {

    const formData = new FormData();
    formData.append('id', id);

    fetch(`/validate`, {
        method: 'POST',
        headers: {
            'X-CSRFToken': getCookie('csrftoken')
        },
        body: formData
    })
        .then(res => res.json())
        .then(data => {
            if (data.error) {
                alert(`❌ Validation failed: ${data.error}`);
            } else {
                alert(`✅ ${data.message}`);
            }
            loadReceipts();
        })
        .catch(err => {
            console.error('Error during validation:', err);
            alert('⚠️ Could not validate file.');
        });
}

function processReceipt(id) {

    const formData = new FormData();
    formData.append('id', id);

    fetch(`/process`, {
        method: 'POST',
        headers: {
            'X-CSRFToken': getCookie('csrftoken')
        },
        body: formData
    })
        .then(res => res.json())
        .then(data => {
            if (data.error) {
                alert(`❌ Processing failed: ${data.error}`);
            } else {
                alert(`✅ ${data.message}`);
            }
            loadReceipts();
        })
        .catch(err => {
            console.error('Error during processing:', err);
            alert('⚠️ Could not process file.');
        });
}