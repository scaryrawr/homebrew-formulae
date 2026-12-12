cask "font-openmono-kinky" do
  version "1.002"
  sha256 "39d0aa4f1b31ef17d47adafa95a0c7600560587eeb833adfced2fbf24578c425"

  url "https://github.com/anomalyco/openmono/releases/download/v#{version}/OpenMonoKinky-#{version}.zip"
  name "OpenMono Kinky"
  desc "Monospace family for code and terminals with alternate letterforms"
  homepage "https://openmono.com/"

  font "OpenMonoKinky-#{version}/ttf", target: "OpenMonoKinky"
end
