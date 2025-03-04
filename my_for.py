#
#
# word = 'python2025'
#
# for letter in word:
#     if letter.isdigit():
#        print(letter)
#
# # циклдын бир айлануусу бул иттерация
# word = 'python2025'
#
# # for letter in word:
# #     if letter.isdigit():
# if  47 < ord(letter) < 58:
#        print(letter)
# word = '23-34python2025'
#
# for letter in word:
#     if letter.isalpha():
# #        print(letter)
# word = input("text: ")
# # print(list(range(1, 11, 3)))
# for i in range(len(word)):
#     if i % 2 == 1:
#         print(word[i])
#



san = int(input("end number: "))
summ = 0
for i in range(san + 1):
    if i % 2 != 0:
        summ = summ + i
print(summ)