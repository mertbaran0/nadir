% 47c capraz dogrulama: sonum dolulugu (ceyregin kendi medyan/MAD'ine gore z < -5 orani, 16 parca ortalamasi ve se)
% Python'dan bagimsiz yazildi; girdi data/matlab_isik/qNN.csv (Python'un normalize akisi), karsilastirma python_sonum.csv.
% Calistirma (proje kokunde): addpath(fullfile(pwd,'matlab')); isik_capraz
D = fullfile(pwd, 'data', 'matlab_isik');
P = csvread(fullfile(D, 'python_sonum.csv'));
n = 0; fark = 0;
for q = 0:17
    yol = fullfile(D, sprintf('q%02d.csv', q));
    if exist(yol, 'file') ~= 2, continue; end
    f = csvread(yol);
    m = median(f);
    mad = 1.4826 * median(abs(f - m));
    if mad > 0, z = (f - m) / mad; else z = zeros(size(f)); end
    olay = z < -5;
    N = numel(olay); k = 16;
    % numpy array_split: ilk mod(N,k) parca bir fazla
    boy = floor(N / k) * ones(1, k); boy(1:mod(N, k)) = boy(1:mod(N, k)) + 1;
    son = cumsum(boy); bas = [1, son(1:end-1) + 1];
    oran = zeros(1, k);
    for i = 1:k, oran(i) = mean(olay(bas(i):son(i))); end
    d = mean(oran); se = std(oran) / sqrt(k);
    n = n + 1;
    fark = max([fark, abs(d - P(n, 1)), abs(se - P(n, 2))]);
end
fprintf('ceyrek %d, en buyuk fark %.3g\n', n, fark);
if fark <= 1e-12, disp('GECTI'); else disp('KALDI'); end
