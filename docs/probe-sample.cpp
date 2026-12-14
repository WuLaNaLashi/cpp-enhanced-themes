// Synthetic coverage file for clangd-21 semantic token probing.  // L1
#define MY_MACRO_ADD(a, b) ((a) + (b))  // L2
#define MAX_COUNT 42  // L3

#include <string>  // L5
#include <utility>  // L6
#include <vector>  // L7

namespace farm {  // L9
namespace detail {  // L10
inline int helper() { return 1; }  // L11
}  // namespace detail  // L12

enum class RobotState { Idle, Moving, Error };  // L14
enum LegacyMode { MODE_A, MODE_B };  // L15

struct Inner { int tag; };  // L17

struct Config {  // L19
  int width;  // L20
  static int instance_count;  // L21
  const double ratio = 0.5;  // L22
  void reset();  // L23
  int area() const { return width * static_cast<int>(ratio); }  // L24
};  // L25

class Robot : public Config {  // L27
public:  // L28
  Robot(int id, std::string name);  // L29
  ~Robot();  // L30
  static int count() { return instance_count; }  // L31
  void drive(const std::string& target);  // L32
private:  // L33
  int id_;  // L34
  std::string name_;  // L35
};  // L36

}  // namespace farm  // L38

using SizeAlias = farm::Config;  // L40
using IntVec = std::vector<int>;  // L41

template <typename T>  // L43
struct Wrapper {  // L44
  T value;  // L45
  T get() const { return value; }  // L46
};  // L47

template <typename T, int N>  // L49
T array_sum(T (&arr)[N]) {  // L50
  T total{};  // L51
  for (int i = 0; i < N; ++i) total += arr[i];  // L52
  return total;  // L53
}  // L54

int free_add(int lhs, int rhs);  // L56

int farm::Config::instance_count = 0;  // L58

int global_counter = 0;  // L60
const int kMaxGlobal = 100;  // L61

int free_add(int lhs, int rhs) {  // L63
  int local_sum = lhs + rhs;  // L64
  const int const_local = 5;  // L65
  static int call_count = 0;  // L66
  ++call_count;  // L67
  return local_sum + const_local + MY_MACRO_ADD(lhs, rhs);  // L68
}  // L69

void farm::Robot::drive(const std::string& target) {  // L71
  auto len = target.size();  // L72
  auto* ptr = &global_counter;  // L73
  auto& ref = global_counter;  // L74
  if (len > 0 && ptr != nullptr && ref == 0) {  // L75
    Config cfg;  // L76
    cfg.width = static_cast<int>(len);  // L77
    cfg.reset();  // L78
    this->id_ = static_cast<int>(len);  // L79
  }  // L80
}  // L81

farm::Robot::Robot(int id, std::string name) : id_(id), name_(std::move(name)) {}  // L83
farm::Robot::~Robot() = default;  // L84

int main() {  // L86
  farm::RobotState st = farm::RobotState::Idle;  // L87
  farm::Robot bot(1, "alpha");  // L88
  bot.drive("home");  // L89
  using namespace farm;  // L90
  LegacyMode lm = MODE_B;  // L91
  RobotState st2 = RobotState::Moving;  // L92
  farm::detail::helper();  // L93

  farm::Config cfg2;  // L95
  cfg2.width = farm::Config::instance_count;  // L96
  int area2 = cfg2.area();  // L97
  int c = farm::Robot::count();  // L98

  Wrapper<double> w;  // L100
  w.value = 3.14;  // L101
  double d = w.get();  // L102

  int arr[] = {1, 2, 3};  // L104
  int s = array_sum(arr);  // L105

  IntVec vec;  // L107
  vec.push_back(kMaxGlobal);  // L108

  SizeAlias alias_cfg;  // L110

  int captured = 10;  // L112
  auto lam = [captured](int lam_param) -> int { return captured + lam_param; };  // L113
  int lam_result = lam(5);  // L114

  bool flag = true;  // L116
  bool off = false;  // L117
  int* np = nullptr;  // L118
  decltype(np) np2 = nullptr;  // L119
  int result = free_add(s, static_cast<int>(MAX_COUNT));  // L120
  (void)result; (void)st; (void)lm; (void)st2; (void)area2; (void)c;  // L121
  (void)d; (void)s; (void)flag; (void)off; (void)lam_result; (void)np2;  // L122
  (void)alias_cfg;  // L123
  return 0;  // L124
}  // L125
