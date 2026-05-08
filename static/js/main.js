document.addEventListener('DOMContentLoaded', () => {
    const form = document.getElementById('certificateForm');
    const formSection = document.getElementById('formSection');
    const resultSection = document.getElementById('resultSection');
    const downloadBtn = document.getElementById('downloadBtn');
    const createAnotherBtn = document.getElementById('createAnotherBtn');

    if (form) {
        form.addEventListener('submit', async (e) => {
            e.preventDefault();
            
            const submitBtn = form.querySelector('button[type="submit"]');
            const originalText = submitBtn.textContent;
            submitBtn.textContent = 'Generating...';
            submitBtn.disabled = true;

            const formData = {
                name: document.getElementById('name').value,
                role: document.getElementById('role').value,
                event: document.getElementById('event').value,
                company: document.getElementById('company').value,
                date: document.getElementById('date').value
            };

            try {
                const response = await fetch('/api/certificates', {
                    method: 'POST',
                    headers: {
                        'Content-Type': 'application/json'
                    },
                    body: JSON.stringify(formData)
                });

                if (!response.ok) {
                    throw new Error('Failed to generate certificate');
                }

                const data = await response.json();
                
                // Render the data on the template
                document.getElementById('certNameRender').textContent = formData.name;
                document.getElementById('certRoleRender').textContent = formData.role;
                document.getElementById('certEventRender').textContent = formData.event;
                document.getElementById('certCompanyRender').textContent = formData.company;
                document.getElementById('certDateRender').textContent = formData.date;
                document.getElementById('certIdRender').textContent = data.id;

                // Hide form, show result
                formSection.style.display = 'none';
                resultSection.style.display = 'flex';
                
            } catch (error) {
                console.error('Error:', error);
                alert('An error occurred while generating the certificate.');
            } finally {
                submitBtn.textContent = originalText;
                submitBtn.disabled = false;
            }
        });
    }

    if (downloadBtn) {
        downloadBtn.addEventListener('click', async () => {
            const originalText = downloadBtn.textContent;
            downloadBtn.textContent = 'Downloading...';
            downloadBtn.disabled = true;
            
            try {
                const certificateElement = document.getElementById('certificateTemplate');
                
                // Using html2canvas to render the element as an image
                const canvas = await html2canvas(certificateElement, {
                    scale: 2, // High resolution
                    useCORS: true,
                    backgroundColor: null
                });
                
                const image = canvas.toDataURL('image/png');
                
                // Create download link
                const link = document.createElement('a');
                link.download = `certificate-${document.getElementById('certNameRender').textContent.replace(/\s+/g, '-')}.png`;
                link.href = image;
                link.click();
                
            } catch (error) {
                console.error('Download error:', error);
                alert('Failed to download image.');
            } finally {
                downloadBtn.textContent = originalText;
                downloadBtn.disabled = false;
            }
        });
    }

    if (createAnotherBtn) {
        createAnotherBtn.addEventListener('click', () => {
            form.reset();
            resultSection.style.display = 'none';
            formSection.style.display = 'block';
        });
    }
});
