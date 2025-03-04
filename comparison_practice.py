#and ->  жана,
#or ->
 # not ->
print( 24 > 25 )
print(25 < 25 and "A" > 'a')

#True -> 1
#False -> 0
#and -> +

print(25 < 25 and "A" > 'a' and 25 >= 25)
#     True    and  False    and   True
#       1      *    0        *    1 = 0

print(25 < 25 or "A" > 'a' or 25 >= 25)
#     True    or   False    or  True
#      1      +     0       +   1 + True
print(1 != 0 or 2 % 2 > 0 and 100 ** 0 == 1)
#      True  or  False    and  True
print('A' > 'Ar' + 25 % 2 == 3 % 2)