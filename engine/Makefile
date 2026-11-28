UNIV ?= ../third_party/universal/include/sw
CXX ?= g++
CXXFLAGS ?= -std=c++20 -O2 -ffp-contract=off -fno-fast-math -I$(UNIV)
TAGS := f64 f32 bf16 fp16 p32e2 p16e2 p16e1 p8e2 p8e1 p8e0
BIN := bin
SOTAGS := fp16 bf16 p16e2 p8e2
MLTAGS := f64 f32 bf16 fp16 p32e2 p16e2 p16e1
all: $(addprefix $(BIN)/lj_,$(TAGS)) $(addprefix $(BIN)/ljso_,$(SOTAGS)) $(addprefix $(BIN)/mlip_,$(MLTAGS))
$(BIN)/mlip_%: mlip.cpp md_common.hpp formats.hpp
	@mkdir -p $(BIN)
	$(CXX) $(CXXFLAGS) -DCOMPUTE_TAG=$* mlip.cpp -o $@
$(BIN)/ljso_%: lj.cpp formats.hpp
	@mkdir -p $(BIN)
	$(CXX) $(CXXFLAGS) -DSTORE_ONLY -DCOMPUTE_TAG=$* lj.cpp -o $@
$(BIN)/lj_%: lj.cpp formats.hpp
	@mkdir -p $(BIN)
	$(CXX) $(CXXFLAGS) -DCOMPUTE_TAG=$* lj.cpp -o $@
clean:
	rm -rf $(BIN)
