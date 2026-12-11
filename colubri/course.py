from .exercises import Lesson, Unit, fill, order, predict, write

COURSE = [
    Unit("Variables", [
        Lesson("Show a message", "print() shows whatever you put between the brackets. Text goes inside quotes, numbers don't.", 'print("Hello")\nprint(42)', [
            predict('print("Hi")', '"Hi"', "print", 'Hi"'),
            fill("Fill the gap to show Python", '___("Python")', "print", "show", "display"),
            predict('print(3 + 4)', "3 + 4", "34", '"7"'),
            order("Show One, then Two, then Three", 'print("One")\nprint("Two")\nprint("Three")'),
            write("Fix this program so it shows Hello", "print(Hello)", 'print("Hello")', "print"),
        ]),
        Lesson("Keep a value", "A variable is a label stuck on a value. The = sign stores the value on the right under the name on the left.", 'age = 12\nprint(age)', [
            predict("age = 12\nage = age + 1\nprint(age)", "12", "age + 1", "121"),
            fill("Store 8 in the variable mark", "mark ___ 8\nprint(mark)", "=", "==", ":"),
            predict("a = 5\nb = a\na = 9\nprint(b)", "9", "a", "14"),
            order("Show double the price", "price = 10\ndouble = price * 2\nprint(double)"),
            write("Create a variable score equal to 50, then show it", "", "score = 50\nprint(score)", "score", "print"),
        ]),
        Lesson("Text and numbers", "With +, two numbers add up and two pieces of text stick together. To put a value inside text, write an f before the quotes and the variable between curly brackets.", 'name = "Lina"\nprint(f"Hello {name}")', [
            predict('print("2" + "3")', "5", "2 + 3", "2 3"),
            predict('name = "Max"\nprint(f"Hi {name}")', "Hi {name}", "fHi Max", "Hi name"),
            fill("Turn the number into text so it can be joined", 'age = 12\nprint("Age: " + ___(age))', "str", "int", "print"),
            predict('print("ha" * 3)', "ha3", "ha ha ha", "ha * 3"),
            write("Using the variable city, show: I live in Lyon", 'city = "Lyon"\n', 'city = "Lyon"\nprint(f"I live in {city}")', "city", "print"),
        ]),
    ]),
    Unit("Conditions", [
        Lesson("True or false", "A comparison is either True or False. Careful: == compares two values, while = stores a value.", "print(5 > 3)\nprint(5 == 3)", [
            predict("print(7 < 4)", "True", "7 < 4", "4"),
            fill("Check that code is equal to 1234", "code = 1234\nprint(code ___ 1234)", "==", "=", "!="),
            predict("print(10 >= 10)", "False", "10", "10 >= 10"),
            predict("print(5 > 3 and 2 > 8)", "True", "5", "True False"),
            write("Show True by comparing the variable age with 18", "age = 20\n", "age = 20\nprint(age >= 18)", "age", "18"),
        ]),
        Lesson("If, then", "if runs a block only when the condition is true. Don't forget the colon, or the 4-space indent.", 'age = 12\nif age < 18:\n    print("Under 18")', [
            predict('mark = 15\nif mark >= 10:\n    print("Pass")\nprint("End")', "Pass", "End", "mark"),
            fill("Complete the condition", 'rain = True\n___ rain:\n    print("Umbrella")', "if", "else", "for"),
            predict('x = 3\nif x > 5:\n    print("Big")\nprint("Done")', "Big\nDone", "Big", "3"),
            order("Show Hot if the temperature is above 25", 'temp = 30\nif temp > 25:\n    print("Hot")'),
            write("Fix both mistakes to show You win", 'score = 100\nif score = 100\n    print("You win")', 'score = 100\nif score == 100:\n    print("You win")', "if", "=="),
        ]),
        Lesson("Otherwise", "else runs when the condition is false. elif tests another condition in between.", 'mark = 8\nif mark >= 10:\n    print("Pass")\nelse:\n    print("Resit")', [
            predict('n = 4\nif n > 5:\n    print("A")\nelse:\n    print("B")', "A", "A\nB", "4"),
            predict('n = 7\nif n > 10:\n    print("A")\nelif n > 5:\n    print("B")\nelse:\n    print("C")', "A", "C", "B\nC"),
            fill("Complete to handle every other case", 'age = 9\nif age >= 18:\n    print("Adult")\n___:\n    print("Child")', "else", "elif", "if"),
            order("Show Even if n is even, otherwise Odd", 'n = 7\nif n % 2 == 0:\n    print("Even")\nelse:\n    print("Odd")'),
            write("Show Positive if n is greater than 0, otherwise Negative", "n = -3\n", 'n = -3\nif n > 0:\n    print("Positive")\nelse:\n    print("Negative")', "if", "else"),
        ]),
    ]),
    Unit("Loops", [
        Lesson("Repeat with for", "for repeats a block. range(3) gives the numbers 0, 1 and 2: it starts at zero and stops just before 3.", "for i in range(3):\n    print(i)", [
            predict("for i in range(2):\n    print(i)", "1\n2", "0\n1\n2", "2"),
            fill("Repeat 5 times", 'for i in ___(5):\n    print("Hop")', "range", "print", "repeat"),
            predict('for i in range(3):\n    print("ha")\nprint("end")', "ha\nend", "ha\nend\nha\nend\nha\nend", "ha\nha\nend"),
            order("Count from 0 to 2, then show Go!", 'for i in range(3):\n    print(i)\nprint("Go!")'),
            write("Show the numbers 0 to 4 with a loop", "", "for i in range(5):\n    print(i)", "for"),
        ]),
        Lesson("Adding up in a loop", "To work out a total, start from 0 before the loop, then add a value on every turn.", "total = 0\nfor n in range(4):\n    total = total + n\nprint(total)", [
            predict("total = 0\nfor n in range(3):\n    total = total + 2\nprint(total)", "2", "2\n4\n6", "3"),
            fill("Add n to the total", "total = 0\nfor n in range(1, 4):\n    total ___ n\nprint(total)", "+=", "=", "=="),
            predict("for n in range(2, 5):\n    print(n)", "2\n3\n4\n5", "0\n1\n2", "2\n5"),
            order("Work out 1 + 2 + 3", "total = 0\nfor n in range(1, 4):\n    total += n\nprint(total)"),
            write("Add up the numbers from 1 to 10 and show the result", "", "s = 0\nfor n in range(1, 11):\n    s += n\nprint(s)", "for"),
        ]),
        Lesson("While", "while repeats as long as the condition stays true. Make sure the condition changes, or the loop never stops.", "n = 3\nwhile n > 0:\n    print(n)\n    n = n - 1", [
            predict("n = 1\nwhile n < 10:\n    n = n * 2\nprint(n)", "8", "10", "2"),
            fill("Repeat while n is positive", "n = 2\n___ n > 0:\n    print(n)\n    n -= 1", "while", "if", "for"),
            predict("n = 5\nwhile n > 6:\n    print(n)\nprint(\"stop\")", "5", "5\nstop", "6"),
            order("Count down 3, 2, 1, Lift-off", 'n = 3\nwhile n > 0:\n    print(n)\n    n -= 1\nprint("Lift-off")'),
            write("This loop never ends: fix it so it shows 1, 2, 3", "n = 1\nwhile n <= 3:\n    print(n)\n", "n = 1\nwhile n <= 3:\n    print(n)\n    n += 1", "while"),
        ]),
    ]),
    Unit("Lists", [
        Lesson("Store several values", "A list goes between square brackets. The first slot is number 0, and [-1] means the last one.", 'fruits = ["apple", "kiwi"]\nprint(fruits[0])', [
            predict('f = ["a", "b", "c"]\nprint(f[1])', "a", "c", "1"),
            fill("Show how many items there are", "marks = [12, 15, 9]\nprint(___(marks))", "len", "max", "range"),
            predict("n = [4, 8, 15]\nprint(n[-1])", "4", "-4", "8"),
            fill("Show the first animal", 'animals = ["cat", "wolf", "bear"]\nprint(animals[___])', "0", "1", "-1"),
            write("Show the second item of the list", 'colours = ["red", "green", "blue"]\n', 'colours = ["red", "green", "blue"]\nprint(colours[1])', "colours"),
        ]),
        Lesson("Change a list", "append() adds an item at the end. You replace a slot by giving it a new value.", "n = [1, 2]\nn.append(3)\nn[0] = 9\nprint(n)", [
            predict("n = [1, 2]\nn.append(5)\nprint(len(n))", "2", "5", "[1, 2, 5]"),
            fill("Add 20 at the end", "n = [10]\nn.___(20)\nprint(n)", "append", "add", "push"),
            predict("n = [7, 8, 9]\nn[0] = 1\nprint(n)", "[7, 8, 9]", "[1, 7, 8, 9]", "[8, 8, 9]"),
            order("Make an empty list, add bread, then show it", 'shopping = []\nshopping.append("bread")\nprint(shopping)'),
            write("Add 4 to the list, then show it", "n = [1, 2, 3]\n", "n = [1, 2, 3]\nn.append(4)\nprint(n)", "append"),
        ]),
        Lesson("Go through a list", "for can go straight through the items of a list, one by one.", 'for f in ["apple", "kiwi"]:\n    print(f)', [
            predict('for x in ["a", "b"]:\n    print(x)', "x\nx", "0\n1", "b"),
            predict("g = 0\nfor n in [3, 9, 5]:\n    if n > g:\n        g = n\nprint(g)", "3", "5", "17"),
            fill("Go through the list", "for n ___ [1, 2, 3]:\n    print(n)", "in", "=", "of"),
            order("Show only the marks above 10", "for mark in [8, 14, 11]:\n    if mark > 10:\n        print(mark)"),
            write("Show the sum of the numbers in the list using a loop", "marks = [12, 15, 9]\n", "marks = [12, 15, 9]\ntotal = 0\nfor n in marks:\n    total += n\nprint(total)", "for"),
        ]),
    ]),
    Unit("Functions", [
        Lesson("Make a function", "def gives a name to a block of code. It only runs when you call that name with brackets.", 'def greet():\n    print("Hello")\n\ngreet()', [
            predict('def shout():\n    print("Aaah")\nshout()\nshout()', "Aaah", "shout", "shout\nshout"),
            predict('def f():\n    print("A")\nprint("B")', "A\nB", "A", "B\nA"),
            fill("Declare the function", '___ hop():\n    print("Hop")\nhop()', "def", "for", "function"),
            order("Define the function, then call it", 'def meow():\n    print("Meow")\nmeow()'),
            write("Make a function say that shows Yes, then call it", "", 'def say():\n    print("Yes")\nsay()', "def say"),
        ]),
        Lesson("Pass information", "Parameters are variables filled in when the function is called.", 'def greet(name):\n    print(f"Hi {name}")\n\ngreet("Ines")', [
            predict("def double(x):\n    print(x * 2)\ndouble(4)", "4", "x * 2", "42"),
            predict("def f(a, b):\n    print(a - b)\nf(3, 10)", "7", "13", "a - b"),
            fill("Pass 5 to the function", "def square(n):\n    print(n * n)\nsquare___", "(5)", "[5]", " = 5"),
            order("Show Hi Noah using a function", 'def greet(name):\n    print("Hi " + name)\ngreet("Noah")'),
            write("Complete the function so it shows three times n", "def triple(n):\n    \n\ntriple(7)", "def triple(n):\n    print(n * 3)\ntriple(7)", "def triple"),
        ]),
        Lesson("Return a result", "return sends a value back to whoever called the function. You can store it in a variable or show it.", "def square(n):\n    return n * n\n\nprint(square(5))", [
            predict("def f(x):\n    return x + 1\nprint(f(f(1)))", "2", "1", "f(2)"),
            fill("Return the sum", "def add(a, b):\n    ___ a + b\nprint(add(2, 3))", "return", "print", "def"),
            predict('def f():\n    return "A"\n    print("B")\nprint(f())', "A\nB", "B", "B\nA"),
            order("Work out, then show, the area of a rectangle", "def area(w, h):\n    return w * h\nresult = area(3, 4)\nprint(result)"),
            write("Write a function biggest that returns the larger of two numbers", "\n\nprint(biggest(8, 3))\nprint(biggest(2, 9))", "def biggest(a, b):\n    if a > b:\n        return a\n    return b\nprint(biggest(8, 3))\nprint(biggest(2, 9))", "def biggest", "return"),
        ]),
    ]),
    Unit("Dictionaries", [
        Lesson("Labels", "A dictionary links keys to values, between curly brackets. You read a value by giving its key in square brackets.", 'age = {"Lina": 12, "Max": 14}\nprint(age["Max"])', [
            predict('d = {"a": 1, "b": 2}\nprint(d["b"])', "1", "b", '"b": 2'),
            fill("Read the price of the apple", 'price = {"apple": 2, "kiwi": 3}\nprint(price[___])', '"apple"', "0", "apple"),
            predict('d = {"x": 5}\nprint(len(d))', "5", "2", "x"),
            order("Make a dictionary, then show the colour of the sky", 'colour = {"sky": "blue"}\nc = colour["sky"]\nprint(c)'),
            write("Make a dictionary capitals where \"France\" is \"Paris\", then show Paris", "", 'capitals = {"France": "Paris"}\nprint(capitals["France"])', "capitals", "{"),
        ]),
        Lesson("Add and check", "You add or change a value by assigning it to a key. The word in tells you whether a key already exists.", 'stock = {"bread": 3}\nstock["milk"] = 2\nprint("milk" in stock)', [
            predict('d = {"a": 1}\nd["a"] = 7\nprint(d["a"])', "1", "8", "a"),
            predict('d = {}\nd["cat"] = 4\nprint(d)', "{}", "cat", "4"),
            fill("Check whether the key exists", 'marks = {"Ali": 15}\nprint("Ali" ___ marks)', "in", "==", "is"),
            predict('d = {"x": 1}\nprint("y" in d)', "True", "None", "1"),
            write("Add the key \"blue\" with the value 3, then show the dictionary", 'marbles = {"red": 5}\n', 'marbles = {"red": 5}\nmarbles["blue"] = 3\nprint(marbles)', "marbles"),
        ]),
        Lesson("Go through a dictionary", "for goes through the keys. The items() method gives the key and the value on every turn.", 'age = {"Lina": 12, "Max": 14}\nfor name, a in age.items():\n    print(name, a)', [
            predict('d = {"a": 1, "b": 2}\nfor k in d:\n    print(k)', "1\n2", "a", "a 1\nb 2"),
            fill("Get the key and the value", 'd = {"x": 1}\nfor k, v in d.___():\n    print(k, v)', "items", "keys", "values"),
            predict('d = {"a": 3, "b": 4}\nprint(sum(d.values()))', "2", "ab", "34"),
            order("Show each fruit with its price", 'price = {"kiwi": 3}\nfor fruit, p in price.items():\n    print(fruit, p)'),
            write("Count the letters of the word with a dictionary, then show it", 'word = "papa"\n', 'word = "papa"\ncount = {}\nfor letter in word:\n    count[letter] = count.get(letter, 0) + 1\nprint(count)', "for", "count"),
        ]),
    ]),
]

# These ids are the keys of saved progress: add new exercises at the end of a lesson,
# never reorder the existing ones.
for _u, _unit in enumerate(COURSE, 1):
    for _i, _lesson in enumerate(_unit.lessons, 1):
        _lesson.id = f"{_u}-{_i}"
        for _n, _exercise in enumerate(_lesson.exercises, 1):
            _exercise["id"] = f"{_lesson.id}-{_n}"

LESSONS = [lesson for unit in COURSE for lesson in unit.lessons]
EXERCISES = {e["id"]: e for lesson in LESSONS for e in lesson.exercises}
