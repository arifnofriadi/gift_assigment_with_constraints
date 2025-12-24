# Gift Assigment with Constraints

## Deskripsi Masalah
Sistem pembagian hadiah untuk n pemain dan m hadiah dengan constraint:
- Setiap pemain mendapat tepat satu hadiah
- Setiap hadiah memiliki syarat (level minimal, penerima sebelumnya)
- Pembagian tidak boleh melanggar aturan
  
## Algoritma Solusi
### Pendekatan Utama
Masalah ini diselesaikan dengan Greedy Algorithm dengan Heuristics yang memodelkan masalah sebagai bipartie matching

- Left side: Players
- Right side: Gifts
- Edge: Player dapat menerima gift tertentu

### Strategi Algoritma
- Build adjecency list: membangun hubungan player-gift yang valid
- Sort players: mengurutkan player berdasarkan jumlah eligible gifts (ascending)
- Greedy assigment: memberikan gift dengan heuristic minimal conflict
- Backtracking: untuk kasus sulit yang jarang terjadi

### 1. Solusi untuk Gift Shortage
 #### Masalah: Jumlah hadiah < Jumlah pemain
 #### Strategi: Priority-Based Assigment

 _algoritma diubah dengan sistem prioritas_
 - Sorting by level: players diurutkan berdasarkan level (descending)
 - Top priority assigment: hanya players dengan level tertinggi yang dapat hadiah
 - Reallocation mechanism: jika perlu, hadiah dapat dialokasikan ulang dari player level lebih rendah

_Implementasi strategy_
- Step 1: sort players by level (highest first)
- Step 2: assign gifts ke top m players saja
- Step 3: jika player high level tidak dapat eligible gift, coba realokasi dari player level lebih rendah
- Step 4: player tanpa hadiah adalah yang levelnya paling rendah

_Keunggulan approach_
- Fair distribution: players level tinggi diprioritaskan
- Maximization: memaksimalkan jumlah player yang dapat hadiah
- Flexibility: Dapat menangani reallocation jika diperlukan
- Efficiency: Tetap O(nxd) complexity

_Contoh skenario_
- 4 players dengan level [5,4,3,1]
- 2 gift tersedia
- Hasil: player level 5 dan 4 dapat hadiah, player level 3 dan 1 tidak dapat

### 2. Kompleksitas Waktu dan Ruang

#### Time Complexity: O(nxd2)

*Dimana*
- n = jumlah players
- d = rata-rata eligible gifts per player
- Untuk sparse constraint d << m

*Breakdown Kompleksitas*
- Build adjacency list: O(nxm) -> O(nxd) untuk sparse cinstraints
- Sort players: O(n log n)
- Greedy assigment: O(nxd) untuk setiap player
- Conflict calculation: O(nxd) untuk setiap pemilihan gift
- Backtrcking (worst case): O(nxd2) 

*Real Perfomance*
- Best case: O(nxd) - semua player punya eligible gifts
- Average case: O(nxd2) - beberapa backtrack diperlukan
- Worts case: O(nxm) - dense constraints

#### Space Complexity: O(nxd)
*Breakdown penggunaan memori*
- Adjacency List: O(n × d) - menyimpan eligible gifts per player
- Assignment Mapping: O(n) - menyimpan hasil assignment
- Available Gifts Set: O(m) - tracking gifts yang tersedia
- Temporary Variables: O(1) - variabel proses

Total: O(n × d + m) → O(n × d) untuk sparse constraints

#### Optimasi untuk Large Scale
*Untuk n = 10^5 dan m = 10^5 dengan sparse constraints:*

- Efficient Data Structures: Menggunakan defaultdict dan set untuk O(1) operations
- Early Termination: Mendeteksi impossible cases early
Limited Backtracking: Hanya untuk kasus sulit yang jarang terjadi
- Batch Processing: Memproses dalam batches untuk memory efficiency

*Performance Estimasi:*

- n = 100,000, m = 100,000, d = 10 (sparse)
- Time: ~10^6 operations (sub-second execution)
- Space: ~10^6 entries (few MB memory usage)


