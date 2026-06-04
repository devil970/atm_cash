// Quick amount buttons
document.querySelectorAll('.quick-btn').forEach(btn => {
  btn.addEventListener('click', () => {
    const input = document.querySelector('input[name="amount"]');
    if (input) input.value = btn.dataset.val;
  });
});

// Auto-dismiss alerts after 4 seconds
document.querySelectorAll('.alert').forEach(alert => {
  setTimeout(() => {
    alert.style.transition = 'opacity .5s';
    alert.style.opacity = '0';
    setTimeout(() => alert.remove(), 500);
  }, 4000);
});

// Card number: allow digits only
const cardInputs = document.querySelectorAll('input[name="card_number"], input[name="to_card"]');
cardInputs.forEach(input => {
  input.addEventListener('input', () => {
    input.value = input.value.replace(/\D/g, '').slice(0, 16);
  });
});
