cask "font-openmono" do
  version "1.002"
  sha256 "2b07d38113893d8cac6398ab05d27f360ab505d0a413eb1834df0da3ded1613b"

  url "https://github.com/anomalyco/openmono/releases/download/v#{version}/OpenMono-#{version}.zip"
  name "OpenMono"
  desc "Monospace family for code and terminals"
  homepage "https://openmono.com/"

  font "OpenMono-#{version}/ttf", target: "OpenMono"
end
