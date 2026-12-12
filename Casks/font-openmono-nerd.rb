cask "font-openmono-nerd" do
  version "1.002"
  sha256 "77ecbe3fa29248543b679f8a9dbb16707074343dfe06fb42bd233fb5d11549ea"

  url "https://github.com/anomalyco/openmono/releases/download/v#{version}/OpenMonoNerd-#{version}.zip"
  name "OpenMono Nerd"
  desc "Monospace family for terminals with Nerd Fonts icons"
  homepage "https://openmono.com/"

  font "OpenMonoNerd-#{version}/ttf", target: "OpenMonoNerd"
end
