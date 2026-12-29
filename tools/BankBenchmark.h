#pragma once
#include <algorithm>
#include <array>
#include <iostream>

inline int benchmarkBank(const juce::String& path)
{
    JuicySFAudioProcessor processor;
    processor.prepareToPlay(44100, 64);
    auto& model = processor.getFluidSynthModel();
    if (!model.loadSoundFont(path, {}))
        return 2;

    juce::AudioBuffer<float> audio(2, 64);
    juce::MidiBuffer midi;
    for (int i = 0; i < 16; ++i)
        midi.addEvent(juce::MidiMessage::noteOn(i + 1, 60 + i, (juce::uint8)90), 0);

    const auto process = [&] {
        audio.clear();
        const auto start = juce::Time::getMillisecondCounterHiRes();
        processor.processBlock(audio, midi);
        const auto elapsed = juce::Time::getMillisecondCounterHiRes() - start;
        midi.clear();
        return elapsed * 1000.0;
    };
    for (int i = 0; i < 100; ++i)
        process();

    std::array<double, 3000> times{};
    for (auto& time : times)
        time = process();
    std::sort(times.begin(), times.end());
    std::cout << "block_us median=" << times[1500] << " p99=" << times[2969]
              << " max=" << times.back() << " budget=" << 64.0e6 / 44100 << '\n';

    double worst = 0;
    for (int i = 0; i < 20; ++i)
    {
        model.requestSoundFont(path, {});
        const auto deadline = juce::Time::getMillisecondCounterHiRes() + 30000;
        while (model.isLoading() && juce::Time::getMillisecondCounterHiRes() < deadline)
            juce::Thread::sleep(1);
        if (model.isLoading() || model.getLoadError().isNotEmpty())
            return 3;
        worst = std::max(worst, process());
        if (model.getActiveRequestForTests() != model.getLatestRequestForTests())
            return 4;
    }
    std::cout << "handoff_max_us=" << worst << " audio_reclaims=" << model.getAudioReclaimsForTests() << '\n';
    return 0;
}
