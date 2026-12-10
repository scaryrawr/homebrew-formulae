cask "font-openmono" do
  version "1.001"
  sha256 "9432b508cb1e7a839262616e6967c58cdafcf18d1ef6dba46d11ac3695637477"

  url "https://github.com/anomalyco/openmono/releases/download/v#{version}/OpenMono-#{version}.zip"
  name "OpenMono"
  desc "Monospace family for code and terminals"
  homepage "https://openmono.com/"

  font "OpenMono-#{version}/ttf", target: "OpenMono"
end
