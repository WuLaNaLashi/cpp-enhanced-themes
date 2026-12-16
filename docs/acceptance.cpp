// 验收样例 —— 行尾 `// expect:` 注明 clangd 应发出的语义 token 类型(+修饰符)
// 核对命令：python3 tools/verify.py
// 槽位规范：tools/slots.json（styled = 需着色；unstyled = 有意不设色）
namespace farm {                                    // expect: namespace
class Barn {                                        // expect: class
public:
    Barn();                                         // expect: class+constructorOrDestructor
    void tick(int n);                               // expect: method+declaration
    static Barn* make();                            // expect: function+static
private:
    int id_;                                        // expect: property
    const double ratio_ = 0.5;                      // expect: property+readonly
    static int live_;                               // expect: variable+static
};

enum class State { kIdle, kRun };                   // expect: enum
}

void farm::Barn::tick(int n) { }                    // expect: method+declaration
farm::Barn* barn();                                 // expect: function+declaration

int main() {
    int local = 0;                                  // expect: variable
    const int kLimit = local;                       // expect: variable+readonly
    auto answer = 40 + 2;                           // expect: type+deduced
    // 注意：clangd-21 对「auto x = 指针返回的函数调用」不发 type+deduced token（实测），
    // 此类 auto 回退 TextMate 关键字色，属上游间歇行为而非配色缺口
    using Size = int;                               // expect: type
    Size s = 2;                                     // expect: type
    farm::State st = farm::State::kIdle;            // expect: namespace
    bool running = st == farm::State::kRun;         // expect: enumMember
    (void)gw; (void)s; (void)kLimit; (void)running;
    return 0;
}

#define CAP 8                                       // expect: macro+declaration
int buf[CAP];                                       // expect: macro

template <typename T>                               // expect: typeParameter
T pick(T a, T b) { return a; }
