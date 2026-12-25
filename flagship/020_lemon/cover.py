import sys, os; sys.argv = [sys.argv[0]] + sys.argv[1:]
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import edit as E, cv2
im = E.grade(cv2.imread(sys.argv[1])[..., ::-1].copy())
a, b, c = E.rgba("CASE 020", 70, E.C.RED, 7), E.rgba("HE THOUGHT LEMON JUICE", 97, E.C.CREAM, 13), E.rgba("MADE HIM INVISIBLE", 124, E.C.YEL, 14)
E.C.over(im, a, 540, 175); E.C.over(im, b, 540, 1395); E.C.over(im, c, 540, 1560)
cv2.imwrite(sys.argv[2], im[..., ::-1])
