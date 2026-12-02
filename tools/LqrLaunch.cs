using System;
using System.Diagnostics;
using System.Globalization;
using System.IO;
using System.Linq;
using System.Text;
using System.Text.RegularExpressions;

internal static class LqrLaunch
{
    private static readonly Regex Name = new Regex(
        @"^(lqr[-+0-9.eE_]*_)(after|roundtrip)\.obj$", RegexOptions.CultureInvariant);
    private static readonly Regex Number = new Regex(
        @"^[-+0-9.eE]+$", RegexOptions.CultureInvariant);

    private static void Main()
    {
        try
        {
            string directory = AppDomain.CurrentDomain.BaseDirectory;
            var exports = Directory.EnumerateFiles(directory, "lqr*after.obj")
                .Concat(Directory.EnumerateFiles(directory, "lqr*roundtrip.obj"));
            var cutoff = DateTime.UtcNow.AddSeconds(-45);
            foreach (string export in exports.Where(path => File.GetLastWriteTimeUtc(path) >= cutoff)
                .OrderByDescending(File.GetLastWriteTimeUtc))
            {
                Match match = Name.Match(Path.GetFileName(export));
                if (!match.Success)
                    continue;
                string prefix = match.Groups[1].Value;
                string[] pieces = prefix.Split('_');
                if (pieces.Length != 7)
                    continue;
                string[] values = pieces.Skip(3).Take(3).ToArray();
                if (!Array.TrueForAll(values, IsNumber))
                    continue;
                string firstClaim = Path.Combine(directory, prefix + "phase1.claim");
                string secondClaim = Path.Combine(directory, prefix + "phase2.claim");
                string phase;
                string claim;
                if (match.Groups[2].Value == "after" && !File.Exists(firstClaim))
                {
                    phase = "1";
                    claim = firstClaim;
                }
                else if (match.Groups[2].Value == "roundtrip" && File.Exists(firstClaim)
                    && File.Exists(Path.Combine(directory, prefix + "after.obj"))
                    && !File.Exists(secondClaim)
                    && File.GetLastWriteTimeUtc(export) >= File.GetLastWriteTimeUtc(firstClaim))
                {
                    phase = "2";
                    claim = secondClaim;
                }
                else
                    continue;

                try
                {
                    using (var marker = new FileStream(claim, FileMode.CreateNew, FileAccess.Write))
                    {
                        byte[] content = Encoding.ASCII.GetBytes(string.Join(" ", values));
                        marker.Write(content, 0, content.Length);
                    }
                }
                catch (IOException) { continue; }
                Run(directory, prefix, phase, values);
                return;
            }
        }
        catch (Exception)
        {
            // ZScript's deadline provides the final error if the folder cannot be read.
        }
    }

    private static void Run(string directory, string prefix, string phase, string[] values)
    {
        string report = Path.Combine(directory, prefix + "report.txt");
        string log = Path.Combine(directory, prefix + "phase" + phase + ".log");
        try
        {
            File.WriteAllText(log, "Worker start " + DateTime.UtcNow.ToString("o") + Environment.NewLine,
                Encoding.UTF8);
            string python = File.ReadAllText(Path.Combine(directory, "lqr_python_path.txt")).Trim();
            if (!Path.IsPathRooted(python) || !File.Exists(python))
                throw new FileNotFoundException("Configured Python interpreter was not found.");
            var start = new ProcessStartInfo
            {
                FileName = python,
                Arguments = "lqr_run_pipeline.py " + phase + " " + string.Join(" ", values) + " " + prefix,
                WorkingDirectory = directory,
                UseShellExecute = false,
                CreateNoWindow = true,
                RedirectStandardOutput = true,
                RedirectStandardError = true
            };
            using (Process child = Process.Start(start))
            {
                var output = child.StandardOutput.ReadToEndAsync();
                var errors = child.StandardError.ReadToEndAsync();
                child.WaitForExit();
                File.AppendAllText(log, output.Result + errors.Result, Encoding.UTF8);
                if (!File.Exists(report))
                    throw new InvalidOperationException("Validator exited without a report. See " + Path.GetFileName(log));
            }
        }
        catch (Exception error)
        {
            File.AppendAllText(log, error.ToString() + Environment.NewLine, Encoding.UTF8);
            if (!File.Exists(report))
            {
                string pending = report + ".launch_pending";
                File.WriteAllText(pending, "LQR_STATUS:FAIL\n[FAIL] " + error.Message + "\n", Encoding.ASCII);
                File.Move(pending, report);
            }
        }
    }

    private static bool IsNumber(string token)
    {
        double value;
        return Number.IsMatch(token)
            && double.TryParse(token, NumberStyles.Float, CultureInfo.InvariantCulture, out value)
            && !double.IsInfinity(value) && !double.IsNaN(value);
    }
}
