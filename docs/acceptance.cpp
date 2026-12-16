#include <string>
#include <vector>

#define MAX_COUNT 8                                 // expect: macro+declaration

namespace example {                                 // expect: namespace

enum class Mode { Idle, Active };                   // expect: enum
struct Point { int x = 0; int y = 0; };             // expect: class

class Base {                                        // expect: class
public:
    virtual ~Base() = default;                      // expect: class+constructorOrDestructor
    virtual void run(int speed) = 0;                // expect: method+declaration
private:
    int size_ = 0;                                  // expect: property
    const double ratio_ = 0.5;                      // expect: property+readonly
    static int live_count;                          // expect: variable+static
};

class Widget : public Base {                        // expect: class
public:
    void run(int speed) override;                   // expect: method+declaration
    static Widget* make();                          // expect: function+static
    [[deprecated]] void legacy();                   // expect: method+deprecated
};

void Widget::run(int speed) { }                     // expect: method+declaration
Widget* Widget::make() { return nullptr; }          // expect: function+static
template <typename T> T pick(T a, T b) { return a; }  // expect: typeParameter
void sink(std::vector<int>& data);                  // expect: parameter
const int kMax = MAX_COUNT;                         // expect: macro

void process(const std::string& name, std::vector<int>& out) {
    Widget w;                                       // expect: class
    Mode m = Mode::Idle;                            // expect: enumMember
    auto value = pick(1, 2);                        // expect: type+deduced
    sink(out);                                      // expect: parameter+usedAsMutableReference
    for (int i = 0; i < kMax; ++i) { out.push_back(i); }  // expect: variable+readonly
}

}  // namespace example

using Size = int;                                   // expect: type

int main() {                                        // expect: function
    std::vector<int> v;                             // expect: namespace
    Size s = example::kMax;                         // expect: variable+readonly
    example::process("demo", v);                    // expect: function
    return s;
}
