n = int(input("бир сан жазыныз: "))
for i in range (1, n + 1):
    summ = 0
    for j in range(1, i + 1):
        summ += j
    print(summ)
