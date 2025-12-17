const audioPath = "/static/audio/";
const sfx = {
    hover: new Audio(audioPath + "hover-sound.wav"),
    click: new Audio(audioPath + "click-sound.wav"),
    deploy: new Audio(audioPath + "deploy-sound.wav"),
    replace: new Audio(audioPath + "replace-sound.wav"),
    close: new Audio(audioPath + "close-sound.wav")
};
Object.values(sfx).forEach(audio => audio.volume = 0.4);

function playSound(type) {
    if (sfx[type]) {
        sfx[type].currentTime = 0;
        sfx[type].play().catch(e => console.log("Audio blocked:", e));
    }
}

let currentSlot = 1;
let charModal, weaponModal, sonataModal;

document.addEventListener('DOMContentLoaded', function() {
    const charEl = document.getElementById('charModal');
    if (charEl) charModal = new bootstrap.Modal(charEl);

    const wpEl = document.getElementById('weaponModal');
    if (wpEl) weaponModal = new bootstrap.Modal(wpEl);

    const snEl = document.getElementById('sonataModal');
    if (snEl) sonataModal = new bootstrap.Modal(snEl);
    
    const hoverEls = document.querySelectorAll('.party-slot, .btn, .char-grid-item, .selection-box, .add-btn-area, input, .result-card, .btn-back');
    hoverEls.forEach(el => el.addEventListener('mouseenter', () => playSound('hover')));

    const clickEls = document.querySelectorAll('.btn, .char-grid-item, .selection-box, .add-btn-area, .btn-back');
    clickEls.forEach(el => {
        el.addEventListener('click', function() {
            if (this.type === 'submit' || this.classList.contains('btn-analyse')) playSound('deploy');
            else playSound('click');
        });
    });
});

function openCharModal(slotIndex) {
    currentSlot = slotIndex;
    if (charModal) charModal.show();
    playSound('click');
}

function selectCharacter(name, weaponType, role, imgPath) {
    if (charModal) charModal.hide();
    playSound('replace');

    document.getElementById(`add-area-${currentSlot}`).style.display = 'none';
    document.getElementById(`char-info-${currentSlot}`).style.display = 'block';

    document.getElementById(`name-display-${currentSlot}`).innerText = name;
    document.getElementById(`role-display-${currentSlot}`).innerText = role;
    document.getElementById(`img-display-${currentSlot}`).src = "/static/" + imgPath;

    document.getElementById(`input-char-${currentSlot}`).value = name;
    document.getElementById(`weapon-type-${currentSlot}`).value = weaponType;

    resetWeapon(currentSlot);
}

function openWeaponModal(slotIndex) {
    currentSlot = slotIndex;
    
    const requiredType = document.getElementById(`weapon-type-${slotIndex}`).value;
    const items = document.querySelectorAll('.weapon-grid-item');
    
    items.forEach(item => {
        if (item.getAttribute('data-type') === requiredType) {
            item.style.display = 'block';
        } else {
            item.style.display = 'none';
        }
    });

    if (weaponModal) weaponModal.show();
    playSound('click');
}

function selectWeapon(name, imgPath) {
    if (weaponModal) weaponModal.hide();
    playSound('replace');

    document.getElementById(`weapon-name-${currentSlot}`).innerText = name;
    document.getElementById(`weapon-img-${currentSlot}`).src = "/static/" + imgPath;
    
    document.getElementById(`input-weapon-${currentSlot}`).value = name;
}

function resetWeapon(slot) {
    document.getElementById(`weapon-name-${slot}`).innerText = "Select Weapon";
    document.getElementById(`weapon-img-${slot}`).src = "https://via.placeholder.com/40?text=?";
    document.getElementById(`input-weapon-${slot}`).value = "";
}

function openSonataModal(slotIndex) {
    currentSlot = slotIndex;
    if (sonataModal) sonataModal.show();
    playSound('click');
}

function selectSonata(name, imgPath) {
    if (sonataModal) sonataModal.hide();
    playSound('replace');

    document.getElementById(`sonata-name-${currentSlot}`).innerText = name;
    document.getElementById(`sonata-img-${currentSlot}`).src = "/static/" + imgPath;
    
    document.getElementById(`input-sonata-${currentSlot}`).value = name;
}