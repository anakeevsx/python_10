#str.split()
message = ' I am AI'

res = message.split()

print(res)

# 123456
#
# message = input('message: ')
# numbers = message.split()
# print(numbers)
# summ = 0
# for i in numbers:
#     summ = summ +int(i)
# print(summ)
#


# numbers = input("a b: ")
# res = numbers.split()
# summ = 0
# for i in range(int(res[0])), int(res[1]) + 1):
#     summ += i
# print(summ)

san = input("san: ")
res = san.split()
i = 0
summ = 0
for i in res:
    if int(i) % 2 == 1:
        summ += int(i)
print(summ)