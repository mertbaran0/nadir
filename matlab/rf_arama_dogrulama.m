% rf_arama_dogrulama.m
% RF tek darbe aramasini (DM izgarasi kaba-ince + yerel taban + kutu izgarasi) MATLAB'da BAGIMSIZ tekrarlar.
% Yardimci fonksiyon: matlab/rf_dene.m (ayni klasorde olmali).
% Girdi: data/matlab_rf/*.csv (araclar/rf_matlab_icin.py uretir). Yalniz ASCII; eski surumler icin dlmread.

% === Python sonuclari (araclar/rf_matlab_icin.py ciktisi) ===
py_dm = 295.60608800129853;
py_t0 = 4883;
py_w = 45;
py_snr = 27.189610976737953;
% ============================================================

TOL = 1e-7;
K_DM = 4.148808e3;
KUTU = [1 2 3 4 6 9 14 20 30 45 68 100 150 225 340 510 770 1150];

kok = fileparts(fileparts(mfilename('fullpath')));
klasor = fullfile(kok, 'data', 'matlab_rf');
fprintf('CSV klasoru: %s\n', klasor);
if ~exist(fullfile(klasor, 'veri.csv'), 'file')
    error('CSV yok. Once terminalde: python araclar/rf_matlab_icin.py');
end
veri = dlmread(fullfile(klasor, 'veri.csv'), ',');
f = dlmread(fullfile(klasor, 'frekans.csv'), ',');
prm = dlmread(fullfile(klasor, 'parametre.csv'), ',');
f = f(:);
tsamp = prm(1); dm_max = prm(2); kaba = prm(3); pencere = prm(4);
[nc, n] = size(veri);
fprintf('Boyut: %d kanal x %d ornek\n', nc, n);

% DM izgarasi: ardisik DM'ler arasinda bant boyu gecikme farki 1 ornek
adim = 1 / (K_DM * (f(end)^-2 - f(1)^-2) / tsamp);
ng = ceil((dm_max + adim) / adim);
g = (0:ng-1) * adim;

% kaba arama
ik = 0:kaba:ng-1;
sk = zeros(size(ik)); tk = zeros(size(ik)); wk = zeros(size(ik));
for a = 1:numel(ik)
    [sk(a), tk(a), wk(a)] = rf_dene(veri, f, tsamp, g(ik(a) + 1), pencere, KUTU, K_DM);
end
[~, jj] = max(sk);
j = ik(jj);
% ince arama (Python: ince listesi once, sonra kaba; ilk en buyuk secilir)
ii = max(j - kaba, 0):min(j + kaba, ng - 1);
si = zeros(size(ii)); ti = zeros(size(ii)); wi = zeros(size(ii));
for a = 1:numel(ii)
    [si(a), ti(a), wi(a)] = rf_dene(veri, f, tsamp, g(ii(a) + 1), pencere, KUTU, K_DM);
end
S_all = [si sk]; T_all = [ti tk]; W_all = [wi wk]; D_all = [g(ii + 1) g(ik + 1)];
[ml_snr, b] = max(S_all);
ml_dm = D_all(b); ml_t0 = T_all(b); ml_w = W_all(b);

fprintf('MATLAB  dm=%.17g  t0=%d  w=%d  snr=%.17g\n', ml_dm, ml_t0, ml_w, ml_snr);
fprintf('Python  dm=%.17g  t0=%d  w=%d  snr=%.17g\n', py_dm, py_t0, py_w, py_snr);
kontroller = {'dm', abs(ml_dm - py_dm) <= TOL; 't0', ml_t0 == py_t0; 'w', ml_w == py_w; ...
              'snr', abs(ml_snr - py_snr) <= TOL};
for a = 1:size(kontroller, 1)
    if kontroller{a, 2}
        durum = 'GECTI';
    else
        durum = 'KALDI';
    end
    fprintf('%-4s -> %s\n', kontroller{a, 1}, durum);
end
