cmake_minimum_required(VERSION 3.24)
project(JUICY_SF_PLUGIN VERSION 1.0.0 LANGUAGES C CXX)
set(CMAKE_CXX_STANDARD 17)
set(CMAKE_CXX_STANDARD_REQUIRED ON)
set(CMAKE_POSITION_INDEPENDENT_CODE ON)

# Build pinned dependencies from source with scripts/build.py.
set(JUICY_JUCE_SOURCE "" CACHE PATH "JUCE source checkout")
option(JUICY_COPY_PLUGIN_AFTER_BUILD "Install into the user plugin folder" OFF)
set(JUICY_FORMATS "VST3;Standalone" CACHE STRING "Plugin formats to build")
if(JUICY_JUCE_SOURCE)
    add_subdirectory("${JUICY_JUCE_SOURCE}" "${CMAKE_BINARY_DIR}/JUCE")
else()
    find_package(JUCE 9.0.5 EXACT CONFIG REQUIRED)
endif()
find_package(Threads REQUIRED)
find_package(FluidSynth 2.6.2 EXACT CONFIG REQUIRED)
if(NOT FLUIDSYNTH_SUPPORT_SF3)
    message(FATAL_ERROR "FluidSynth must include SF3 support; use scripts/build.py")
endif()
juce_add_plugin(JuicySFPlugin
    ICON_BIG resources/Logo512.png
    COMPANY_NAME RobCZart82
    COMPANY_WEBSITE "https://github.com/RobCZart82/fluid-juicy-sf2"
    BUNDLE_ID uk.co.birchlabs.juicysfplugin
    DESCRIPTION "Audio plugin to play soundfonts"
    IS_SYNTH TRUE
    NEEDS_MIDI_INPUT TRUE
    NEEDS_MIDI_OUTPUT FALSE
    IS_MIDI_EFFECT FALSE
    EDITOR_WANTS_KEYBOARD_FOCUS TRUE
    COPY_PLUGIN_AFTER_BUILD ${JUICY_COPY_PLUGIN_AFTER_BUILD}
    APP_SANDBOX_ENABLED TRUE
    APP_SANDBOX_OPTIONS com.apple.security.files.user-selected.read-only
    HARDENED_RUNTIME_ENABLED TRUE
    VST3_CATEGORIES Instrument Synth
    AU_MAIN_TYPE kAudioUnitType_MusicDevice
    AU_SANDBOX_SAFE TRUE
    PLUGIN_MANUFACTURER_CODE Blbs
    # Preserve the original CMake ID (historical Projucer used a different ID).
    PLUGIN_CODE Jsfp
    FORMATS ${JUICY_FORMATS}
    PLUGIN_NAME "Fluid Juicy SF2"
    PRODUCT_NAME "Fluid_Juicy_SF2")
add_subdirectory(Source)
# JUCE 9 uses C++17 class template argument deduction in its MIDI scheduler.
# MSVC's legacy permissive parser misreads unique_lock lock(mutex) there.
target_compile_options(JuicySFPlugin PUBLIC
    $<$<COMPILE_LANG_AND_ID:CXX,MSVC>:/permissive->
    $<$<COMPILE_LANG_AND_ID:CXX,MSVC>:/Zc:__cplusplus>)
target_compile_definitions(JuicySFPlugin PUBLIC
    JUCE_WEB_BROWSER=0 JUCE_USE_CURL=0 DONT_SET_USING_JUCE_NAMESPACE=1
    JUCE_VST3_CAN_REPLACE_VST2=0)
target_link_libraries(JuicySFPlugin PRIVATE
    juce::juce_audio_utils FluidSynth::libfluidsynth
    PUBLIC juce::juce_recommended_config_flags juce::juce_recommended_warning_flags)
option(JUICY_BUILD_TESTS "Build processor regression tests" OFF)
if(JUICY_BUILD_TESTS)
    target_compile_definitions(JuicySFPlugin PUBLIC JUICY_ENABLE_TEST_HOOKS=1)
    enable_testing()
    juce_add_console_app(JuicyRegressionTests PRODUCT_NAME "Juicy regression tests")
    target_sources(JuicyRegressionTests PRIVATE tests/ProcessorTests.cpp)
    target_link_libraries(JuicyRegressionTests PRIVATE JuicySFPlugin)
    # The processor headers include JUCE and FluidSynth headers, whose include
    # paths are private to the shared-code target. Reuse them without compiling
    # a second copy of the JUCE modules into the test executable.
    target_include_directories(JuicyRegressionTests PRIVATE
        $<TARGET_PROPERTY:JuicySFPlugin,INCLUDE_DIRECTORIES>)
    find_package(Python3 REQUIRED COMPONENTS Interpreter)
    set_property(DIRECTORY APPEND PROPERTY CMAKE_CONFIGURE_DEPENDS tests/make_fixture.py)
    execute_process(COMMAND "${Python3_EXECUTABLE}" "${CMAKE_SOURCE_DIR}/tests/make_fixture.py"
        "${CMAKE_BINARY_DIR}/test-sine.sf2" COMMAND_ERROR_IS_FATAL ANY)
    # Exercise the pinned codec stack with original data, without shipping a bank.
    add_executable(JuicySF3Fixture tests/MakeVorbisFixture.cpp)
    target_compile_features(JuicySF3Fixture PRIVATE cxx_std_17)
    target_link_libraries(JuicySF3Fixture PRIVATE SndFile::sndfile)
    add_dependencies(JuicyRegressionTests JuicySF3Fixture)
    add_test(NAME sf3-vorbis-fixture COMMAND JuicySF3Fixture "${CMAKE_BINARY_DIR}/test-sine.ogg")
    set_tests_properties(sf3-vorbis-fixture PROPERTIES FIXTURES_SETUP sf3Vorbis TIMEOUT 15)
    add_test(NAME sf3-bank-fixture COMMAND "${Python3_EXECUTABLE}" "${CMAKE_SOURCE_DIR}/tests/make_fixture.py"
        "${CMAKE_BINARY_DIR}/test-parts.sf3" --vorbis "${CMAKE_BINARY_DIR}/test-sine.ogg")
    set_tests_properties(sf3-bank-fixture PROPERTIES FIXTURES_REQUIRED sf3Vorbis FIXTURES_SETUP sf3Bank TIMEOUT 15)
    add_test(NAME sf3-processor-regressions COMMAND JuicyRegressionTests --sf3-regressions
        "${CMAKE_BINARY_DIR}/test-parts.sf3")
    set_tests_properties(sf3-processor-regressions PROPERTIES FIXTURES_REQUIRED sf3Bank TIMEOUT 30)
    add_test(NAME processor-regressions COMMAND JuicyRegressionTests "${CMAKE_BINARY_DIR}/test-sine.sf2")
    set_tests_properties(processor-regressions PROPERTIES TIMEOUT 30)
    add_test(NAME bank-acceptance-harness-smoke COMMAND JuicyRegressionTests --bank-smoke
        "${CMAKE_BINARY_DIR}/test-parts.sf2" "${CMAKE_BINARY_DIR}/bank-acceptance-smoke.json")
    set_tests_properties(bank-acceptance-harness-smoke PROPERTIES TIMEOUT 30)
    add_test(NAME bank-inventory COMMAND "${Python3_EXECUTABLE}" "${CMAKE_SOURCE_DIR}/tests/BankInventoryTests.py")
    add_test(NAME exported-source-regressions COMMAND "${Python3_EXECUTABLE}"
        "${CMAKE_SOURCE_DIR}/tests/BuildSourceTests.py")
    add_test(NAME source-packaging-regressions COMMAND "${Python3_EXECUTABLE}"
        "${CMAKE_SOURCE_DIR}/tests/PackageSourceTests.py")
    add_test(NAME archive-extraction-regressions COMMAND "${Python3_EXECUTABLE}"
        "${CMAKE_SOURCE_DIR}/tests/ArchiveTests.py")
endif()
