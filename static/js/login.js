const form = document.getElementById('#formLogin');
form.addEventListener('submit', function(event) {
    event.preventDefault(); // Prevent the default form submission
    console.log('Formulario enviado');
    const username = document.getElementById('username').value;
    const password = document.getElementById('password').value;
    const data = { username: username, password: password };
    loadData(data);
    // Aquí puedes realizar la llamada a la API para autenticar al usuario
});
function loadData(data){
   fetch('/login', {
       method: 'POST',
       headers: {
           'Content-Type': 'application/json'
       },
       body: JSON.stringify(data)
   })
   .then(response => response.json())
   .then(data => {
       console.log('Success:', data);
   })
   .catch((error) => {
       console.error('Error:', error);
   });
}
