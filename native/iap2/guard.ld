SECTIONS {
 . = 0;
 .text : { KEEP(*(.text.entry)) *(.text) *(.text.*) *(.rodata*) }
 /DISCARD/ : { *(.ARM.exidx*) *(.ARM.extab*) *(.comment) *(.note*) }
}
