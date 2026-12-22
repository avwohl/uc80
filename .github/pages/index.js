const filter = document.querySelector('#filter');
const sections = document.querySelectorAll('#topics section');

function findDocuments() {
  const words = filter.value.trim().toLowerCase().split(/\s+/);
  let count = 0;
  for (const section of sections) {
    const topic = section.querySelector('h2').textContent;
    let matches = 0;
    for (const item of section.querySelectorAll('li')) {
      const text = (topic + ' ' + item.textContent).toLowerCase();
      item.hidden = !words.every(word => text.includes(word));
      if (!item.hidden) matches++;
    }
    section.hidden = matches === 0;
    count += matches;
  }
  document.querySelector('#total').textContent = count === 1 ? '1 document' : count + ' documents';
}

filter.addEventListener('input', findDocuments);
filter.parentElement.hidden = false;
findDocuments();
