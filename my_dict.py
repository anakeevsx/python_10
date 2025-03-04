# # from string import digits
#
# digits = {
#     1:'one',
#     2:'two',
#     3:'three',
#     4:'four',
#     5:'five'
# }
# print(digits[2])
#
# types = {
#     'int':10,
#     "float":10.0,
#     'str': 'python',
#     'bool': True,
#     'list':[1, 2, 3, 4, 5,]
# }
# print(types["str"][3])
# types['None'] = "Arsen"
# print(types)
#
#
#
# people = {"Abdumalik":16,
#           "Stash":17,
#           "Argen":16}

n = input("name: ")
s = input("age: ")
people = {"Abdumalik":16,
          "Stash":17,
          "Argen":16}
people[s] = n
print(people)