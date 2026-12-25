import sys, os; sys.argv = [sys.argv[0]] + sys.argv[1:]
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import edit as E, cv2
im = E.grade(cv2.imread(sys.argv[1])[..., ::-1].copy())
a, b, c = E.rgba("CASE 022", 70, E.C.RED, 7), E.rgba("THIS CHEESE SENT HIM", 110, E.C.CREAM, 13), E.rgba("TO PRISON", 190, E.C.YEL, 14)
E.C.over(im, a, 540, 175); E.C.over(im, b, 540, 1450); E.C.over(im, c, 540, 1630)
cv2.imwrite(sys.argv[2], im[..., ::-1])
