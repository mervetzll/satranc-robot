# Yedek tasarım: eski 5 eksenli kol + RoboChess uzun çeneli gripper

Bu dal (`yedek-tasarim`) asıl tasarımdan ayrı tutulur. Asıl tasarım, ekibin 4 eksenli DS5160 kolu, `main` dalında ve ayrı bir pakette sürüyor.
Burada eski 5 eksenli kolun ölçüleri aynen korunur, yalnız tutucu yeni uzun çeneli gripperla değiştirildi:
- kol: L1 100, L2 240, L3 300 mm;
- servolar: MG996R, DS3235, DS3218, MG996R, MG90S;
- taban tahtadan 95 mm.

## Ne değişti

| Dosya | Değişiklik |
|---|---|
| `urdf/satranc_robotu.urdf.xacro` | Eski paralel tutucu kaldırıldı. Yerine ekibin gripper gövdesi, ön plakası, 12 dişli pinyonu ve iki uzun çene (STL) geldi. L4 = 263,4 mm (bilek → J5 flanşı 42 mm + flanş → taşın tabanı 221,4 mm). Çene eklemi −1…+6,5 mm. Gripper kütlesi 104 g, çeneler 2 × 26,6 g. |
| `satranc_robotu/geometry.py` | Gerçek RoboChess taş ölçüleri (şah 95 mm … piyon 50 mm). Tutma noktası taşın tabanı, her taş Ø22 halkadan tutulur. Tutucu eğimi 0° (dik iniş). Taşıma yüksekliği: taşın tabanı 100 mm'de. Yan tepsiler 30 mm aralıkla (Boardson). |
| `satranc_robotu/world_models.py` | Boardson tahtası (18 mm ızgara ve tepsiler) ile taşların STL meshleri. Taşın çarpışma modeli: taban, Ø22 halka ve ince üst gövde. |
| `satranc_robotu/move_executor.py` | Çene açık/kapalı değerleri yeni gripper için. |
| `launch/gazebo.launch.py` | `gz_args` seçeneği (örneğin pencere açmadan `gz_args:="-r -s empty.sdf"`). |
| `meshes/` | Gripper, çeneler, tahta ve 6 taşın STL dosyaları. |

## Test sonuçları

### 1. Çene eğim testi (`tests/yedek/egim_cene.py`)

Uzun çene taşın şekline göre yapıldığı için eğik inemiyor. Eski kol uzak sıralarda 20°, yakın sıralarda −15° eğiliyordu.
Sonuçlar mm cinsinden boşluk; eksi değer çarpma demek.

| Eğim | Eğim, çenelerin açıldığı yöne dik: hedef şah | Bu yönde: komşu taş | Eğim, çenelerin açıldığı yönde: hedef şah | Bu yönde: komşu taş |
|---|---|---|---|---|
| 0° | 1,25 | 1,00 | 1,25 | 1,00 |
| 1° | 0,52 | 1,02 | **−0,17** | **−0,43** |
| 2° | **−0,10** | 1,08 | **−1,59** | **−1,87** |
| 5° | **−0,88** | 1,51 | **−5,80** | **−6,24** |
| 20° | 2,71 | 0,19 | **−7,85** | **−7,86** |

**Sonuç:** tutucu dik inmeli. Bu dalda eğim 0° yapıldı.

### 2. Erişim testi (`tests/yedek/erisim_eski.py`)

Kural: gripper dik iner; üç yükseklikte de çözüm olmalı (tutma, +50 mm, taşıma +100 mm). Eklemler servo aralığında kalmalı. Linkler taşların tepesine (95 mm) inmemeli.

```
      a  b  c  d  e  f  g  h   (8. sıra tabana en yakın)
  8   ✓  ✓  ✓  ✓  ✓  ✓  ✓  ✓
  7   ✓  ✓  ✓  ✓  ✓  ✓  ✓  ✓
  ...
  2   ✓  ✓  ✓  ✓  ✓  ✓  ✓  ✓
  1   ✗  ✗  ✗  ✓  ✓  ✗  ✗  ✗        ulaşılan 58/64
```

- 1. sırada a1, b1, c1, f1, g1, h1: taşı kaldırırken kolun 544–553 mm uzanması gerekiyor, boyu 540 mm.
- Yakın sıralar sorunsuz. Dirsek en çok 137° katlanıyor (d8); bu katlanmanın kol parçalarında gerçekten mümkün olduğu ayrıca denetlenmeli.
- Yan tepsilerin en uzak gözü (15. göz) de ulaşılamaz.

Paketin kendi ters kinematiği (`Geometry.ik`) aynı 6 kareyi buluyor.

### 3. Statik tork testi (`tests/yedek/tork_eski.py`)

Değerler kg·cm, yüzde 6 V durma torkuna oran.

| Durum | Omuz DS3235 (32) | Dirsek DS3218 (20,5) | Bilek MG996R (11) |
|---|---|---|---|
| Eski tutucu, kol yatay, 45 g şah | 15,5 (%48) | 7,0 (%34) | 0,8 (%7) |
| **Yeni gripper, kol yatay, 45 g şah** | **23,7 (%74)** | **12,6 (%61)** | **3,1 (%28)** |
| Yeni gripper, kol yatay, 100 g yük | 27,9 (%87) | 15,5 (%76) | 4,4 (%40) |
| Yeni gripper, gerçek çalışma (gripper dik, 58 kare, şah) | 18,8 (%59, a1) | 9,5 (%46, c1) | ~0 |

Kabuller:
- kol 3,1 g/cm (alüminyum ve kablo);
- servolar: DS3218 60 g, MG996R 55 g, MG90S 13,4 g;
- gripper: gövde ile plaka ve dişli 79 g, ES3054 20 g, 2 çene 53,2 g, adaptör 5 g.

Durma torku sürekli tork değildir. Kol uzun süre tam açık tutulmamalı.

### 4. Gazebo testi

Pencere açmadan Gazebo'da e2e4 oynandı, Stockfish e7e5 ile cevap verdi. Kol iki hamleyi de yaptı.
e2 piyonu çenelerle sürtünmeyle kavranıp taşındı ve e4'te (x 0,025, y −0,025 m) durdu.

## Bilinen eksikler

- Gripper gövdesinin bilek çatalı (ekip modelinde bileğin arkasında kalan 19 mm), J5 flanşına bağlanacak bir adaptörle değiştirilmeli. Adaptör çizilmedi, 5 g sayıldı.
- 1. sıradaki 6 kareye kol yetişmiyor. Yürütücü böyle bir hamlede "Ulaşılamayan nokta" hatası verir ve durur.
- Tarayıcı simülatörü (`docs/simulator.html`) ve sunum dosyaları hâlâ eski tutucuyu gösteriyor.

## Çalıştırma (WSL)

```bash
bash ~/satranc-robot-yedek/scripts/yedek_kur.sh       # ilk kez: ~/yedek_ws içinde derler
bash ~/satranc-robot-yedek/scripts/yedek_baslat.sh    # Gazebo + kol + Stockfish
bash ~/satranc-robot-yedek/scripts/yedek_hamle.sh e2e4
```
