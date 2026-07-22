const copyButton = document.getElementById('copy-btn');
const contentDiv = document.getElementById('to-copy');

copyButton.addEventListener('click', async () => {
  try {
    // create clone of text and put it off screen
    let clone = contentDiv.cloneNode(true);

    clone.style.position = 'absolute';
    clone.style.left = '-9999px';
    document.body.appendChild(clone);

    // remove the warning messages
    let warningGroups = clone.querySelectorAll('.warning-group');
    warningGroups.forEach(group => {
      group.remove(); // This removes the HTML element and all its text from the clone
    });

    // Find record bodies and a spacer after the div
    let recordBody = clone.querySelectorAll('.record-body');
    recordBody.forEach(group => {
      group.insertAdjacentText('afterend', '||SPACER||');
    });

    // copy text without warnings
    let textToCopy = clone.innerText.trim();
    
    // remove line breaks
    textToCopy = textToCopy.replace(/[\r\n]+/g, '\n');

    // swap line break placeholders with a line break
    textToCopy = textToCopy.replace(/\n?\|\|SPACER\|\|\n?/g, '\n\n');

    // delete clone
    document.body.removeChild(clone);

    // copy to clipboard
    await navigator.clipboard.writeText(textToCopy);

    const originalText = copyButton.innerText;
    copyButton.innerText = 'Copied!';

    // Change the button text back after 2 seconds
    setTimeout(() => {
      copyButton.innerText = originalText;
    }, 2000);

  } catch (err) {
    console.error('Failed to copy text: ', err);
    alert('Failed to copy to clipboard.');
  }
});