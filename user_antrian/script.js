// Fungsi untuk mengambil data antrian dari API Flask
function fetchAntrian() {
  fetch('http://localhost:5000/api/queue')
    .then(res => res.json())
    .then(data => {
      // Update nomor antrian saat ini
      document.getElementById('current-number').innerText = data.current || "Belum Ada";

      // Update daftar antrian
      const listContainer = document.getElementById('antrian-list');
      listContainer.innerHTML = "";

      if (data.queue.length === 0) {
        listContainer.innerHTML = "<li class='empty'>Tidak ada antrian</li>";
      } else {
        data.queue.forEach((nomor) => {
          const li = document.createElement('li');
          li.innerText = `Nomor ${nomor}`;
          listContainer.appendChild(li);
        });
      }
    })
    .catch(err => {
      console.error('Gagal mengambil data:', err);
      document.getElementById('current-number').innerText = "Error";
      document.getElementById('antrian-list').innerHTML = "<li class='error'>Gagal mengambil data</li>";
    });
}

// Fungsi untuk menambah antrian baru
function addToQueue() {
  fetch('http://localhost:5000/api/queue/add', {
    method: 'POST',
    headers: {
      'Content-Type': 'application/json',
    }
  })
  .then(res => res.json())
  .then(data => {
    if (data.success) {
      alert(data.message);
      fetchAntrian(); // Refresh data
    }
  })
  .catch(err => {
    console.error('Gagal menambah antrian:', err);
    alert('Gagal menambah antrian');
  });
}

// Fungsi untuk memanggil antrian berikutnya
function nextQueue() {
  fetch('http://localhost:5000/api/queue/next', {
    method: 'POST',
    headers: {
      'Content-Type': 'application/json',
    }
  })
  .then(res => res.json())
  .then(data => {
    if (data.success) {
      fetchAntrian(); // Refresh data
    }
  })
  .catch(err => {
    console.error('Gagal memanggil antrian berikutnya:', err);
    alert('Gagal memanggil antrian berikutnya');
  });
}

// Event listeners untuk tombol
document.addEventListener('DOMContentLoaded', function() {
  // Tambah event listener untuk tombol tambah antrian
  const addButton = document.getElementById('add-queue-btn');
  if (addButton) {
    addButton.addEventListener('click', addToQueue);
  }

  // Tambah event listener untuk tombol next
  const nextButton = document.getElementById('next-queue-btn');
  if (nextButton) {
    nextButton.addEventListener('click', nextQueue);
  }
});

// Ambil data setiap 3 detik untuk update realtime
fetchAntrian();
setInterval(fetchAntrian, 3000);
