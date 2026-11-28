% 73. dal capraz dogrulamasi (GBT 4-8 GHz kor test). Ne yapar: listenin MJD sutununu taramalarin baslik
% zamanlariyla karsilastirip taramaya dusen darbe sayisini (A0) ve K1/K2 iki yonlu binom P degerlerini yeniden hesaplar.
% Neye bagli: data/bl73/matlab_girdi.txt (Python yazar), data/bl73_liste/zhang2018_tablo2.csv.
kok = fullfile(fileparts(mfilename('fullpath')), '..');
d = fullfile(kok, 'data', 'bl73');
% jsondecode eski MATLAB'da yok: Python sayilari duz metne yazar (data/bl73/matlab_girdi.txt; satirlar: tstart sure x2,
% S ve N icin T_ustu C_ustu T_saat C_saat P, sonra A0 n ve listedeki darbe sayisi). Liste CSV'si burada ayrica okunur.
g = fopen(fullfile(d, 'matlab_girdi.txt'), 'r'); G = fscanf(g, '%f'); fclose(g);
tara = reshape(G(1:4), 2, 2)';  YS = G(5:9)'; YN = G(10:14)'; A0n = G(15); nliste = G(16);
f = fopen(fullfile(kok, 'data', 'bl73_liste', 'zhang2018_tablo2.csv'), 'r');
ad = strsplit(strtrim(fgetl(f)), ',');
kol = find(~cellfun(@isempty, strfind(lower(ad), 'mjd')));
assert(numel(kol) == 1, 'MJD sutunu tek degil');
m = [];
while true
    s = fgetl(f);
    if ~ischar(s), break; end
    p = strsplit(s, ',');
    if numel(p) >= kol
        v = str2double(p{kol});
        if ~isnan(v), m(end + 1) = v; end %#ok<AGROW>
    end
end
fclose(f);
taramada = 0;
taramalar = {'0011', '0012'};
for i = 1:2
    sure = tara(i, 2);
    t = (m - tara(i, 1)) * 86400;
    taramada = taramada + sum(t >= 0 & t <= sure);
end
ok = true;
fprintf('A0: listede %d darbe, taramaya dusen %d (Python %d)\n', numel(m), taramada, A0n);
ok = ok && taramada == A0n && numel(m) == nliste;
yontemler = {'S', 'N'};
for j = 1:2
    k = yontemler{j};
    if j == 1, y = YS; else, y = YN; end
    p = y(4) / (y(3) + y(4)); n = y(1) + y(2);
    pm = zeros(1, n + 1);
    for i = 0:n
        pm(i + 1) = nchoosek(n, i) * p ^ i * (1 - p) ^ (n - i);
    end
    P = min(1, sum(pm(pm <= pm(y(2) + 1) * (1 + 1e-9))));
    fprintf('%s: T %d, C %d, P = %.6f (Python %.6f)\n', k, y(1), y(2), P, y(5));
    ok = ok && abs(P - y(5)) < 1e-9;
end
if ok
    disp('73. DAL CAPRAZ DOGRULAMASI: GECTI');
else
    disp('73. DAL CAPRAZ DOGRULAMASI: KALDI');
end
