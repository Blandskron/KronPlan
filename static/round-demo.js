(() => {
    // Solo datos ficticios. La página pública no se conecta a ninguna sala.
    const sample = document.querySelector('.sample-round');
    const button = sample.querySelector('button');
    const cards = sample.querySelectorAll('strong');
    const values = Array.from(cards, card => card.textContent);
    function showExample(revealed) {
        sample.classList.toggle('revealed', revealed);
        cards.forEach((card, i) => {
            card.textContent = revealed ? values[i] : 'K';
            card.setAttribute('aria-hidden', String(!revealed));
        });
        sample.querySelector('[role=status]').textContent = revealed ? 'Votos: ' + values.join(', ') : 'Cartas ocultas';
        button.textContent = revealed ? 'Repetir ejemplo' : 'Revelar cartas';
    }
    showExample(false);
    button.hidden = false;
    button.addEventListener('click', () => showExample(!sample.classList.contains('revealed')));
})();
