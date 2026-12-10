cask "font-openmono-kinky" do
  version "1.001"
  sha256 "b054472f69770da0dc687c1cf8f7cffefff57025dc11235cfee365725578a796"

  url "https://github.com/anomalyco/openmono/releases/download/v#{version}/OpenMonoKinky-#{version}.zip"
  name "OpenMono Kinky"
  desc "Monospace family for code and terminals with alternate letterforms"
  homepage "https://openmono.com/"

  font "OpenMonoKinky-#{version}/ttf", target: "OpenMonoKinky"
end
