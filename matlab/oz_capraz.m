% 48c capraz dogrulama: agirlikli kalinti z = M*(y*sqrt(w)), gecikme-1 oz-iliski r1 ve aktarilan eps ile Monte Carlo p.
% Python'dan bagimsiz yazildi. Girdi data/matlab_oz/ (py -I gercek/yuruyus_48c.py matlab).
% Calistirma (proje kokunde): addpath(fullfile(pwd,'matlab')); oz_capraz
function oz_capraz()
D = fullfile(pwd, 'data', 'matlab_oz');
PY = csvread(fullfile(D, 'python.csv'));
f = 0;
for i = 0:4
    A = csvread(fullfile(D, sprintf('seri%d.csv', i)));
    y = A(:, 1); se = A(:, 2); X = A(:, 3:end);
    eps = csvread(fullfile(D, sprintf('eps%d.csv', i)));
    sw = sqrt(1 ./ (se .^ 2 + PY(i + 1, 1)));
    Xw = X .* repmat(sw, 1, size(X, 2));
    M = eye(numel(y)) - Xw * pinv(Xw);
    r = oz_r1(M * (y .* sw));
    Z = eps * M';
    rs = zeros(size(Z, 1), 1);
    for k = 1:size(Z, 1), rs(k) = oz_r1(Z(k, :)'); end
    p = (1 + sum(rs >= r - 1e-12)) / (size(Z, 1) + 1);
    f = max(f, abs(p - PY(i + 1, 2)));
    fprintf('seri %d: r1 = %.6f, p = %.4f (Python %.4f)\n', i, r, p, PY(i + 1, 2));
end
fprintf('en buyuk p farki %.3g\n', f);
if f == 0, disp('GECTI'); else disp('KALDI'); end
end

function r = oz_r1(z)
z = z - mean(z);
r = sum(z(2:end) .* z(1:end - 1)) / max(sum(z .^ 2), 1e-300);
end
