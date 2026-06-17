/* =========================================
   FEMLY MCM — FORM LOGIC
   ========================================= */

(function () {
  'use strict';

  /* ---- STATE ---- */
  var currentStep = 0;
  var totalSteps = 12;
  var draftKey = 'femly_mcm_draft';

  /* ---- ELEMENTS ---- */
  var sections = document.querySelectorAll('.form-section');
  var tabs = document.querySelectorAll('.tab-pill');
  var progressFill = document.getElementById('progressFill');
  var progressPct = document.getElementById('progressPct');
  var sectionLabel = document.getElementById('sectionLabel');
  var sectionsRemaining = document.getElementById('sectionsRemaining');
  var continueBtn = document.getElementById('continueBtn');
  var backBtn = document.getElementById('backBtn');
  var submitBtn = document.getElementById('submitBtn');
  var saveDraftBtn = document.getElementById('saveDraftBtn');
  var mainForm = document.getElementById('mainForm');
  var formContainer = document.getElementById('formContainer');
  var thankyouScreen = document.getElementById('thankyouScreen');
  var referenceId = document.getElementById('referenceId');

  /* ---- INIT ---- */
  function init() {
    goToStep(currentStep);
    setupTagInputs();
    setupFileUploads();
    setupTriggerOthers();
    setupWaterSlider();
    setupTabClicks();
    loadDraft();
    setupNoneCheckboxes();

    continueBtn.addEventListener('click', handleContinue);
    backBtn.addEventListener('click', handleBack);
    saveDraftBtn.addEventListener('click', function (e) {
      e.preventDefault();
      saveDraft();
      showDraftConfirmation();
    });
    mainForm.addEventListener('submit', handleSubmit);
  }

  /* ---- NAVIGATION ---- */
  function goToStep(step) {
    sections.forEach(function (s, i) {
      s.classList.toggle('active', i === step);
    });
    tabs.forEach(function (t, i) {
      t.classList.toggle('active', i === step);
    });

    currentStep = step;
    updateProgress();
    updateNavButtons();
    scrollToTop();
  }

  function updateProgress() {
    var pct = Math.round((currentStep / totalSteps) * 100);
    var trackWidth = progressFill.parentElement.offsetWidth;
    progressFill.style.width = pct + '%';
    progressPct.textContent = pct + '%';
    sectionLabel.textContent = 'Section ' + (currentStep + 1) + ' of ' + totalSteps;

    var remaining = totalSteps - currentStep - 1;
    sectionsRemaining.textContent = remaining > 0 ? remaining + ' section' + (remaining === 1 ? '' : 's') + ' remaining' : 'Last section';
  }

  function updateNavButtons() {
    // Back button
    if (currentStep === 0) {
      backBtn.classList.add('hidden');
    } else {
      backBtn.classList.remove('hidden');
    }

    // Continue button — hide on last step (submit is there)
    if (currentStep === totalSteps - 1) {
      continueBtn.style.display = 'none';
    } else {
      continueBtn.style.display = '';
    }

    // Scroll active tab into view
    var activeTab = tabs[currentStep];
    if (activeTab) {
      activeTab.scrollIntoView({ behavior: 'smooth', block: 'nearest', inline: 'center' });
    }
  }

  function handleContinue() {
    if (validateStep(currentStep)) {
      if (currentStep < totalSteps - 1) {
        goToStep(currentStep + 1);
      }
    }
  }

  function handleBack() {
    if (currentStep > 0) {
      goToStep(currentStep - 1);
    }
  }

  function scrollToTop() {
    window.scrollTo({ top: 0, behavior: 'smooth' });
  }

  /* ---- TAB CLICKS ---- */
  function setupTabClicks() {
    tabs.forEach(function (tab, i) {
      tab.addEventListener('click', function () {
        // Allow navigating to visited/earlier steps
        if (i <= currentStep || validateStep(currentStep)) {
          goToStep(i);
        }
      });
    });
  }

  /* ---- VALIDATION ---- */
  function validateStep(step) {
    var section = sections[step];
    if (!section) return true;

    var valid = true;

    // Clear previous errors
    section.querySelectorAll('.field-error.visible').forEach(function (el) {
      el.classList.remove('visible');
    });
    section.querySelectorAll('.field-input.error, .field-select.error').forEach(function (el) {
      el.classList.remove('error');
    });

    // Text/email/number inputs
    section.querySelectorAll('input[required]:not([type="radio"]):not([type="checkbox"]):not([type="file"])').forEach(function (input) {
      if (!input.value.trim()) {
        markInputError(input);
        valid = false;
      }
    });

    // Selects
    section.querySelectorAll('select[required]').forEach(function (sel) {
      if (!sel.value) {
        sel.classList.add('error');
        var err = sel.closest('.field-group') && sel.closest('.field-group').querySelector('.field-error');
        if (err) err.classList.add('visible');
        valid = false;
      }
    });

    // Radio groups
    section.querySelectorAll('[data-radio-group]').forEach(function (g) {
      var name = g.dataset.radioGroup;
      if (!section.querySelector('input[name="' + name + '"]:checked')) {
        valid = false;
      }
    });

    // Required radio groups (find all radio groups with required on first input)
    var radioGroups = {};
    section.querySelectorAll('input[type="radio"][required]').forEach(function (input) {
      radioGroups[input.name] = true;
    });
    Object.keys(radioGroups).forEach(function (name) {
      if (!section.querySelector('input[name="' + name + '"]:checked')) {
        var group = section.querySelector('input[name="' + name + '"]');
        if (group) {
          var fg = group.closest('.field-group');
          if (fg) {
            var err = fg.querySelector('.field-error');
            if (err) err.classList.add('visible');
          }
        }
        valid = false;
      }
    });

    // Textareas
    section.querySelectorAll('textarea[required]').forEach(function (ta) {
      if (!ta.value.trim()) {
        ta.classList.add('error');
        var err = ta.closest('.field-group') && ta.closest('.field-group').querySelector('.field-error');
        if (err) err.classList.add('visible');
        valid = false;
      }
    });

    if (!valid) {
      // Scroll to first error
      var firstError = section.querySelector('.field-input.error, .field-select.error, .field-error.visible');
      if (firstError) {
        firstError.scrollIntoView({ behavior: 'smooth', block: 'center' });
      }
    }

    return valid;
  }

  function markInputError(input) {
    input.classList.add('error');
    var fg = input.closest('.field-group');
    if (fg) {
      var err = fg.querySelector('.field-error');
      if (err) err.classList.add('visible');
    }

    input.addEventListener('input', function () {
      if (input.value.trim()) {
        input.classList.remove('error');
        var e = input.closest('.field-group') && input.closest('.field-group').querySelector('.field-error');
        if (e) e.classList.remove('visible');
      }
    }, { once: true });
  }

  /* ---- SUBMIT ---- */
  function handleSubmit(e) {
    e.preventDefault();

    // Validate last step
    if (!validateStep(currentStep)) return;

    // Check consent
    var consent = document.getElementById('consentCheck');
    var consentError = document.getElementById('consentError');
    if (consent && !consent.checked) {
      consentError.classList.add('visible');
      return;
    }
    if (consentError) consentError.classList.remove('visible');

    // Show processing state on button
    submitBtn.textContent = 'Processing...';
    submitBtn.disabled = true;

    var formData = new FormData(mainForm);
    fetch(mainForm.action, {
      method: 'POST',
      body: formData
    }).then(function (response) {
      return response.json();
    }).then(function (payload) {
      console.log('Form submitted successfully:', payload);

      var refId = (payload && payload.reference_id) || ('FML-' + Date.now().toString(36).toUpperCase() + '-' + Math.random().toString(36).substr(2, 4).toUpperCase());
      if (referenceId) referenceId.textContent = refId;

      formContainer.classList.add('hidden');
      thankyouScreen.classList.remove('hidden');
      document.querySelector('.form-nav').style.display = 'none';
      document.querySelector('.progress-bar-wrapper').style.display = 'none';
      try { localStorage.removeItem(draftKey); } catch (ex) {}
      window.scrollTo({ top: 0, behavior: 'smooth' });
    }).catch(function (error) {
      console.error('Submission failed:', error);
      submitBtn.textContent = 'Submit My Health Profile';
      submitBtn.disabled = false;
      alert('Submission failed. Please try again.');
    });
  }

  /* ---- TAG INPUTS ---- */
  function setupTagInputs() {
    setupTagInput('medicationInput', 'medicationTags', 'medicationsHidden');
    setupTagInput('supplementInput', 'supplementTags', 'supplementsHidden');
    setupTagInput('dislikeInput', 'dislikeTags', 'dislikeHidden');
  }

  function setupTagInput(inputId, listId, hiddenId) {
    var input = document.getElementById(inputId);
    var list = document.getElementById(listId);
    var hidden = document.getElementById(hiddenId);
    if (!input || !list) return;

    var tags = [];

    function render() {
      list.innerHTML = '';
      tags.forEach(function (tag, i) {
        var item = document.createElement('span');
        item.className = 'tag-item';
        item.innerHTML = tag + '<span class="tag-remove" data-i="' + i + '">×</span>';
        list.appendChild(item);
      });
      if (hidden) hidden.value = tags.join(', ');
    }

    list.addEventListener('click', function (e) {
      if (e.target.classList.contains('tag-remove')) {
        var idx = parseInt(e.target.dataset.i, 10);
        tags.splice(idx, 1);
        render();
      }
    });

    input.addEventListener('keydown', function (e) {
      if (e.key === 'Enter' || e.key === ',') {
        e.preventDefault();
        var val = input.value.trim().replace(/,$/, '');
        if (val && !tags.includes(val)) {
          tags.push(val);
          render();
        }
        input.value = '';
      } else if (e.key === 'Backspace' && !input.value && tags.length) {
        tags.pop();
        render();
      }
    });

    // Click on wrap to focus input
    var wrap = input.closest('.tag-input-wrap');
    if (wrap) {
      wrap.addEventListener('click', function () { input.focus(); });
    }
  }

  /* ---- FILE UPLOADS ---- */
  function setupFileUploads() {
    // Blood test
    setupFileUpload('bloodTestFile', 'bloodTestPreview', 'bloodTestUploadBox', true);
    // Progress photos
    ['photoFront', 'photoBack', 'photoLeft', 'photoRight'].forEach(function (id) {
      setupPhotoUpload(id);
    });
  }

  function setupFileUpload(inputId, previewId, boxId, multi) {
    var input = document.getElementById(inputId);
    var preview = document.getElementById(previewId);
    var box = document.getElementById(boxId);
    if (!input) return;

    var browseLink = box && box.querySelector('.browse-link');
    if (browseLink) {
      browseLink.addEventListener('click', function (e) {
        e.preventDefault();
        input.click();
      });
    }

    if (box) {
      box.addEventListener('click', function (e) {
        if (e.target !== browseLink) input.click();
      });
    }

    input.addEventListener('change', function () {
      if (!preview) return;
      preview.innerHTML = '';
      Array.from(input.files).forEach(function (file) {
        var item = document.createElement('div');
        item.className = 'upload-preview-item';
        item.textContent = file.name;
        preview.appendChild(item);
      });
    });

    // Drag and drop
    if (box) {
      box.addEventListener('dragover', function (e) { e.preventDefault(); box.style.borderColor = 'var(--crimson)'; });
      box.addEventListener('dragleave', function () { box.style.borderColor = ''; });
      box.addEventListener('drop', function (e) {
        e.preventDefault();
        box.style.borderColor = '';
        if (e.dataTransfer.files.length) {
          input.files = e.dataTransfer.files;
          input.dispatchEvent(new Event('change'));
        }
      });
    }
  }

  function setupPhotoUpload(inputId) {
    var input = document.getElementById(inputId);
    if (!input) return;
    var previewId = inputId + 'Preview';
    var preview = document.getElementById(previewId);

    input.addEventListener('change', function () {
      if (!input.files[0] || !preview) return;
      var reader = new FileReader();
      reader.onload = function (e) {
        preview.innerHTML = '<img src="' + e.target.result + '" alt="preview" />';
        var label = input.closest('.photo-upload-label');
        if (label) {
          label.style.padding = '0';
          label.style.border = '2px solid var(--crimson)';
        }
      };
      reader.readAsDataURL(input.files[0]);
    });
  }

  /* ---- TRIGGER OTHERS ---- */
  function setupTriggerOthers() {
    document.querySelectorAll('.trigger-other').forEach(function (el) {
      el.addEventListener('change', function () {
        var targetId = el.dataset.target;
        var target = document.getElementById(targetId);
        if (!target) return;
        target.classList.toggle('hidden', !el.checked);
      });
    });

    // Pincode lookup and manual reveal
    var pincodeInput = document.querySelector('.pincode-input');
    var manualLink = document.querySelector('.link-manual');
    var pincodeExtras = document.getElementById('pincodeExtras');
    var cityField = document.getElementById('cityField');
    var stateSelect = document.getElementById('stateSelect');
    var cityInput = document.getElementById('cityInput');

    function showManual() {
      if (pincodeExtras) pincodeExtras.classList.remove('hidden');
      if (cityField) cityField.classList.remove('hidden');
    }

    if (manualLink) {
      manualLink.addEventListener('click', function (e) {
        e.preventDefault();
        showManual();
        var first = (pincodeExtras || cityField) && (pincodeExtras.querySelector('select, input') || cityField.querySelector('select, input'));
        if (first) first.focus();
      });
    }

    if (pincodeInput) {
      var debounceTimer = null;
      pincodeInput.addEventListener('input', function () {
        clearTimeout(debounceTimer);
        debounceTimer = setTimeout(function () {
          var val = pincodeInput.value.replace(/\D/g, '').trim();
          if (val.length !== 6) return;
          fetch('https://api.postalpincode.in/pincode/' + val)
            .then(function (res) { return res.json(); })
            .then(function (data) {
              if (Array.isArray(data) && data[0] && data[0].Status === 'Success' && data[0].PostOffice && data[0].PostOffice.length) {
                var po = data[0].PostOffice[0];
                // Fill state and city
                if (stateSelect) {
                  var opt = Array.from(stateSelect.options).find(function (o) { return o.textContent.trim().toLowerCase() === (po.State || '').toLowerCase(); });
                  if (opt) {
                    stateSelect.value = opt.value || opt.textContent;
                  } else {
                    var newOpt = document.createElement('option');
                    newOpt.textContent = po.State || '';
                    newOpt.selected = true;
                    stateSelect.appendChild(newOpt);
                  }
                }
                if (cityInput) cityInput.value = po.District || po.Region || po.Division || po.Name || '';
                if (pincodeExtras) pincodeExtras.classList.remove('hidden');
                if (cityField) cityField.classList.remove('hidden');
              } else {
                showManual();
              }
            }).catch(function () { showManual(); });
        }, 300);
      });
    }
  }

  /* ---- NONE CHECKBOXES ---- */
  function setupNoneCheckboxes() {
    document.querySelectorAll('.chip-group').forEach(function (group) {
      var noneInput = group.querySelector('input[value="none"]');
      if (!noneInput) return;

      var others = Array.from(group.querySelectorAll('input[type="checkbox"]')).filter(function (i) { return i !== noneInput; });

      noneInput.addEventListener('change', function () {
        if (noneInput.checked) {
          others.forEach(function (o) {
            o.checked = false;
            var triggerTarget = o.dataset.target;
            if (triggerTarget) {
              var el = document.getElementById(triggerTarget);
              if (el) el.classList.add('hidden');
            }
          });
        }
      });

      others.forEach(function (other) {
        other.addEventListener('change', function () {
          if (other.checked) {
            noneInput.checked = false;
          }
        });
      });
    });
  }

  /* ---- WATER SLIDER ---- */
  function setupWaterSlider() {
    var slider = document.getElementById('waterSlider');
    var display = document.getElementById('waterValue');
    if (!slider || !display) return;
    slider.addEventListener('input', function () {
      display.textContent = slider.value;
    });
  }

  /* ---- DRAFT SAVE / LOAD ---- */
  function collectFormData() {
    var data = {};
    var inputs = mainForm.querySelectorAll('input[name]:not([type="file"]), select[name], textarea[name]');
    inputs.forEach(function (el) {
      if (el.type === 'radio' || el.type === 'checkbox') {
        if (el.checked) {
          if (!data[el.name]) data[el.name] = [];
          if (!Array.isArray(data[el.name])) data[el.name] = [data[el.name]];
          data[el.name].push(el.value);
        }
      } else {
        data[el.name] = el.value;
      }
    });
    data.__step = currentStep;
    return data;
  }

  function saveDraft() {
    try {
      var data = collectFormData();
      localStorage.setItem(draftKey, JSON.stringify(data));
      var dot = document.querySelector('.draft-status');
      if (dot) {
        var orig = dot.innerHTML;
        dot.innerHTML = '<span class="draft-dot"></span> Draft saved';
        setTimeout(function () { dot.innerHTML = orig; }, 1500);
      }
    } catch (e) {}
  }

  function showDraftConfirmation() {
    var modal = document.getElementById('draftModal');
    if (!modal) return;
    modal.classList.remove('hidden');
    var ok = document.getElementById('draftModalOk');
    var close = document.getElementById('draftModalClose');
    function hide() { modal.classList.add('hidden'); }
    if (ok) ok.onclick = hide;
    if (close) close.onclick = hide;
  }

  function loadDraft() {
    try {
      var raw = localStorage.getItem(draftKey);
      if (!raw) return;
      var data = JSON.parse(raw);
      Object.keys(data).forEach(function (name) {
        if (name === '__step') return;
        var val = data[name];
        var inputs = mainForm.querySelectorAll('[name="' + CSS.escape(name) + '"]');
        inputs.forEach(function (el) {
          if (el.type === 'radio' || el.type === 'checkbox') {
            var vals = Array.isArray(val) ? val : [val];
            el.checked = vals.includes(el.value);
            if (el.checked && el.dataset.target) {
              var target = document.getElementById(el.dataset.target);
              if (target) target.classList.remove('hidden');
            }
          } else if (el.tagName === 'SELECT' || el.tagName === 'TEXTAREA' || el.type === 'text' || el.type === 'email' || el.type === 'tel' || el.type === 'number' || el.type === 'range') {
            el.value = Array.isArray(val) ? val[0] : val;
            if (el.id === 'waterSlider') {
              var disp = document.getElementById('waterValue');
              if (disp) disp.textContent = el.value;
            }
          }
        });
      });

      if (data.__step) {
        goToStep(parseInt(data.__step, 10) || 0);
      }
    } catch (e) {}
  }

  /* ---- AUTO-SAVE DRAFT PERIODICALLY ---- */
  setInterval(saveDraft, 30000); // local save only, no popup

  /* ---- PROFESSION OTHER ---- */
  var professionSelect = document.querySelector('[name="profession"]');
  var professionOther = document.getElementById('professionOther');
  if (professionSelect && professionOther) {
    professionSelect.addEventListener('change', function () {
      professionOther.classList.toggle('hidden', professionSelect.value !== 'Other');
    });
  }

  /* ---- SKIP MEALS ---- */
  var skipMeals = document.querySelectorAll('[name="skip_meals"]');
  var skipTypeGroup = document.getElementById('skipMealTypeGroup');
  skipMeals.forEach(function (r) {
    r.addEventListener('change', function () {
      if (skipTypeGroup) {
        skipTypeGroup.classList.toggle('hidden', r.value === 'never');
      }
    });
  });

  /* ---- LAUNCH ---- */
  init();

})();
