document.addEventListener('DOMContentLoaded', () => {
    const hero = document.querySelector('.hero');
    const heroTitle = document.querySelector('.hero h1');
    const bgSpans = document.querySelectorAll('.bg-animation span');
    const themeToggle = document.getElementById('theme-toggle');
    const themeMode = document.getElementById('theme-mode');
    const fontSizeSelector = document.getElementById('font-size-selector');
    const downloadNotes = document.getElementById('download-notes');
    const copyButtons = document.querySelectorAll('.copy-button');
    const downloadButtons = document.querySelectorAll('.download-button');
    const openPdfUpload = document.getElementById('open-pdf-upload');
    const openAudioUpload = document.getElementById('open-audio-upload');
    const openImageUpload = document.getElementById('open-image-upload');
    const hiddenAudioUpload = document.getElementById('hidden-audio-upload');
    const hiddenImageUpload = document.getElementById('hidden-image-upload');
    const quickAudioForm = document.getElementById('quick-audio-form');
    const quickImageForm = document.getElementById('quick-image-form');
    const planTracker = document.querySelector('.plan-tracker');
    const planId = planTracker?.dataset.planId;
    const planPercent = planTracker?.querySelector('.plan-percent');
    const planCheckboxes = planTracker?.querySelectorAll('input[type="checkbox"]');

    const clamp = (value, min, max) => Math.min(Math.max(value, min), max);

    const handleMouseMove = (event) => {
        const x = (event.clientX / window.innerWidth) * 2 - 1;
        const y = (event.clientY / window.innerHeight) * 2 - 1;

        bgSpans.forEach((span, index) => {
            const intensity = [20, 14, 10][index] || 12;
            span.style.transform = `translate3d(${x * intensity}px, ${y * intensity}px, 0)`;
        });

        if (!hero || !heroTitle) return;

        const rect = hero.getBoundingClientRect();
        const localX = ((event.clientX - rect.left) / rect.width - 0.5) * 2;
        const localY = ((event.clientY - rect.top) / rect.height - 0.5) * 2;

        heroTitle.style.transform = `perspective(900px) rotateY(${localX * 8}deg) rotateX(${-localY * 8}deg) skewX(-1deg)`;
    };

    const resetHero = () => {
        if (!heroTitle) return;
        heroTitle.style.transform = 'perspective(800px) rotateX(2deg) skewX(-1deg)';
    };

    const downloadText = (filename, text) => {
        const blob = new Blob([text], { type: 'text/plain;charset=utf-8' });
        const link = document.createElement('a');
        link.href = URL.createObjectURL(blob);
        link.download = filename;
        document.body.appendChild(link);
        link.click();
        link.remove();
        URL.revokeObjectURL(link.href);
    };

    const setThemeText = () => {
        if (!themeToggle) return;
        const isDark = document.body.classList.contains('theme-dark');
        themeToggle.textContent = isDark ? 'Switch to Light Theme' : 'Switch to Dark Theme';
    };

    const applyPalette = (mode) => {
        const root = document.documentElement;
        if (mode === 'soft') {
            root.style.setProperty('--page-bg', '#fff9f7');
            root.style.setProperty('--page-bg-image1', 'rgba(255,169,120,0.16)');
            root.style.setProperty('--page-bg-image2', 'rgba(242,124,255,0.12)');
            root.style.setProperty('--page-bg-image3', 'rgba(255,213,153,0.12)');
            root.style.setProperty('--button-bg', 'linear-gradient(135deg, #f76ba1, #ffb86c 48%, #ffd793)');
            root.style.setProperty('--text-color', '#10223d');
        } else {
            root.style.setProperty('--page-bg', '#f8fbff');
            root.style.setProperty('--page-bg-image1', 'rgba(61,177,255,0.16)');
            root.style.setProperty('--page-bg-image2', 'rgba(152,138,255,0.14)');
            root.style.setProperty('--page-bg-image3', 'rgba(0,188,212,0.1)');
            root.style.setProperty('--button-bg', 'linear-gradient(135deg, #2f76ff, #23c3ff 48%, #7c86ff)');
            root.style.setProperty('--text-color', '#10223d');
        }
        if (themeMode) {
            themeMode.textContent = mode === 'soft' ? 'Bright Palette' : 'Soft Palette';
            localStorage.setItem('studygenie-palette', mode);
        }
    };

    const applyFontSize = (size) => {
        const root = document.documentElement;
        const scale = size === 'small' ? 0.92 : size === 'large' ? 1.12 : 1;
        root.style.setProperty('--font-scale', scale);
        if (fontSizeSelector) {
            fontSizeSelector.value = size;
            localStorage.setItem('studygenie-fontSize', size);
        }
    };

    const updatePlanProgress = () => {
        if (!planTracker || !planPercent || !planCheckboxes) return;
        const checked = Array.from(planCheckboxes).filter((checkbox) => checkbox.checked).length;
        const total = planCheckboxes.length || 1;
        const progress = Math.round((checked / total) * 100);
        planPercent.textContent = `${progress}%`;
    };

    const savePlanState = () => {
        if (!planId || !planCheckboxes) return;
        const state = Array.from(planCheckboxes).map((checkbox) => checkbox.checked);
        localStorage.setItem(`plan-${planId}`, JSON.stringify(state));
    };

    const loadPlanState = () => {
        if (!planId || !planCheckboxes) return;
        const saved = localStorage.getItem(`plan-${planId}`);
        if (!saved) return;
        try {
            const state = JSON.parse(saved);
            planCheckboxes.forEach((checkbox, index) => {
                checkbox.checked = state[index] || false;
            });
            updatePlanProgress();
        } catch (error) {
            console.warn('Unable to load study plan state', error);
        }
    };

    const restoreControls = () => {
        const palette = localStorage.getItem('studygenie-palette') || 'bright';
        applyPalette(palette);
        const fontSize = localStorage.getItem('studygenie-fontSize') || 'medium';
        applyFontSize(fontSize);
    };

    const getTextFromTarget = (targetId) => {
        const target = document.getElementById(targetId);
        return target ? target.textContent.trim() : '';
    };

    if (themeToggle) {
        const storedTheme = localStorage.getItem('studygenie-theme');
        if (storedTheme === 'dark') {
            document.body.classList.add('theme-dark');
        }
        setThemeText();
        themeToggle.addEventListener('click', () => {
            document.body.classList.toggle('theme-dark');
            localStorage.setItem('studygenie-theme', document.body.classList.contains('theme-dark') ? 'dark' : 'light');
            setThemeText();
        });
    }

    if (themeMode) {
        const savedPalette = localStorage.getItem('studygenie-palette') || 'bright';
        applyPalette(savedPalette);
        themeMode.addEventListener('click', () => {
            const nextPalette = themeMode.textContent.includes('Soft') ? 'soft' : 'bright';
            applyPalette(nextPalette);
        });
    }

    if (fontSizeSelector) {
        const savedSize = localStorage.getItem('studygenie-fontSize') || 'medium';
        applyFontSize(savedSize);
        fontSizeSelector.addEventListener('change', (event) => {
            applyFontSize(event.target.value);
        });
    }

    if (downloadNotes) {
        downloadNotes.addEventListener('click', () => {
            const text = document.getElementById('notes-storage')?.value || '';
            if (text) downloadText('study-notes.txt', text);
        });
    }

    if (openPdfUpload) {
        openPdfUpload.addEventListener('click', () => {
            document.getElementById('pdf-upload')?.click();
        });
    }

    if (openAudioUpload) {
        openAudioUpload.addEventListener('click', () => {
            (hiddenAudioUpload || document.getElementById('audio-upload'))?.click();
        });
    }

    const imagePreviewPanel = document.getElementById('image-preview-panel');
    const imagePreviewImg = document.getElementById('image-preview-img');
    const imagePreviewName = document.getElementById('image-preview-name');
    const uploadSelectedImage = document.getElementById('upload-selected-image');
    const clearSelectedImage = document.getElementById('clear-selected-image');

    const resetImagePreview = () => {
        if (!imagePreviewPanel) return;
        imagePreviewImg.src = '';
        imagePreviewName.textContent = 'Selected image';
        imagePreviewPanel.hidden = true;
        if (hiddenImageUpload) hiddenImageUpload.value = '';
    };

    const showImagePreview = (file) => {
        if (!imagePreviewPanel || !imagePreviewImg || !imagePreviewName) return;
        const objectUrl = URL.createObjectURL(file);
        imagePreviewImg.src = objectUrl;
        imagePreviewName.textContent = file.name;
        imagePreviewPanel.hidden = false;
    };

    if (openImageUpload && hiddenImageUpload) {
        openImageUpload.addEventListener('click', () => {
            hiddenImageUpload.click();
        });
        hiddenImageUpload.addEventListener('change', (event) => {
            if (!event.target.files || !event.target.files.length) return;
            showImagePreview(event.target.files[0]);
        });
    }

    if (uploadSelectedImage) {
        uploadSelectedImage.addEventListener('click', () => {
            quickImageForm?.submit();
        });
    }

    if (clearSelectedImage) {
        clearSelectedImage.addEventListener('click', () => {
            resetImagePreview();
        });
    }

    if (hiddenAudioUpload) {
        hiddenAudioUpload.addEventListener('change', (event) => {
            if (!event.target.files || !event.target.files.length) return;
            quickAudioForm?.submit();
        });
    }

    copyButtons.forEach((button) => {
        button.addEventListener('click', () => {
            const targetId = button.dataset.copyTarget;
            const text = getTextFromTarget(targetId);
            if (!text) return;
            navigator.clipboard.writeText(text).then(() => {
                button.textContent = 'Copied!';
                setTimeout(() => { button.textContent = 'Copy'; }, 1200);
            });
        });
    });

    downloadButtons.forEach((button) => {
        button.addEventListener('click', () => {
            const targetId = button.dataset.downloadTarget;
            const filename = button.dataset.downloadName || 'download.txt';
            const text = getTextFromTarget(targetId);
            if (text) downloadText(filename, text);
        });
    });

    if (planCheckboxes) {
        planCheckboxes.forEach((checkbox) => {
            checkbox.addEventListener('change', () => {
                updatePlanProgress();
                savePlanState();
            });
        });
        loadPlanState();
        updatePlanProgress();
    }

    if (hero && heroTitle) {
        hero.addEventListener('mouseenter', () => heroTitle.classList.add('hovered'));
        hero.addEventListener('mouseleave', () => {
            heroTitle.classList.remove('hovered');
            resetHero();
        });
    }

    restoreControls();
    document.addEventListener('mousemove', handleMouseMove);
});
