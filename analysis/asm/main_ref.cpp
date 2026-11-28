// keeps every kernel alive in a linked executable so objdump shows resolved direct calls
extern "C" { void* kernel_table[] = {0}; }
int main() { return 0; }
