SIM = icarus
TOPLEVEL_LANG = verilog
VERILOG_SOURCES = $(CURDIR)/top_module.sv $(CURDIR)/sub_modules.sv 
COMPILE_ARGS += -g2012

COCOTB_TOPLEVEL = top_module
COCOTB_TEST_MODULES = test_top_modules

include $(shell cocotb-config --makefiles)/Makefile.sim

