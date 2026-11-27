% 48b capraz dogrulama: dosya_ozellik(niceleme=True) seviye ve seviye_se (8 bit nicemleme tabani).
% Python'dan bagimsiz yazildi. Girdi data/matlab_nicem/ (py -I araclar/nicem_matlab_icin.py).
% Calistirma (proje kokunde): addpath(fullfile(pwd,'matlab')); nicem_capraz
function nicem_capraz()
D = fullfile(pwd, 'data', 'matlab_nicem');
f = 0;
for i = 0:4
    x = csvread(fullfile(D, sprintf('x%d.csv', i)));
    P = csvread(fullfile(D, sprintf('py%d.csv', i)));
    [s, se] = nc_ozellik(x, 16, 16, 64);
    f = max([f, max(abs(s(:) - P(:, 1))), max(abs(se(:) - P(:, 2)))]);
end
fprintf('en buyuk fark %.3g\n', f);
if f <= 1e-12, disp('GECTI'); else disp('KALDI'); end
end

function [s, se] = nc_ozellik(x, alt, np_, kutu)
nb = floor(size(x, 1) / alt);
T = floor(floor(size(x, 2) / np_) / kutu) * kutu;
sev = zeros(np_, nb); med = zeros(np_, nb);
for i = 1:np_
    p = x(1:nb * alt, (i - 1) * T + 1:i * T);
    for b = 1:nb
        blok = p((b - 1) * alt + 1:b * alt, :);
        med(i, b) = median(blok(:));
    end
    lg = log10(max(med(i, :), 1e-6));
    sev(i, :) = lg - median(lg);
end
s = mean(sev, 1);
se = std(sev, 0, 1) / sqrt(np_);
mb = max(mean(med, 1), 0.5);
taban = sqrt((1 ./ mb .^ 2 + 1 / median(mb) ^ 2) / 12) / log(10);
se = max(se, taban);
end
