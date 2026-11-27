% 43c capraz dogrulama: simetrik, Gumbel puanli birlesik p. S (6 oktav x 41 uye; sutun 1 veri).
% Python'dan bagimsiz yazildi. Girdi data/matlab_birlesik/ (py -I gercek/periyodiklik_43c.py matlab).
% Calistirma (proje kokunde): addpath(fullfile(pwd,'matlab')); simetrik_capraz
function simetrik_capraz()
D = fullfile(pwd, 'data', 'matlab_birlesik');
PY = csvread(fullfile(D, 'python.csv'));
fq = 0; fp = 0;
for i = 0:4
    S = csvread(fullfile(D, sprintf('S%d.csv', i)));
    qp = csvread(fullfile(D, sprintf('q%d.csv', i)));
    nn = size(S, 2);
    m = mean(S, 2); s = std(S, 0, 2);
    beta = max(s * sqrt(6) / pi, 1e-12); mu = m - 0.5772156649015329 * beta;
    x = (S - repmat(mu, 1, nn)) ./ repmat(beta, 1, nn);
    q = log(max(-expm1(-exp(-x)), 1e-300));
    T = min(q, [], 1);
    p = sum(T <= T(1) + 1e-12) / nn;
    fq = max(fq, max(abs(q(:) - qp(:))));
    fp = max(fp, abs(p - PY(i + 1)));
    fprintf('seri %d: p = %.4f (Python %.4f)\n', i, p, PY(i + 1));
end
fprintf('en buyuk q farki %.3g, p farki %.3g\n', fq, fp);
if fq <= 1e-12 && fp == 0, disp('GECTI'); else disp('KALDI'); end
end
