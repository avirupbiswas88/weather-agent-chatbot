{{- define "weather-agent.name" -}}
{{- default .Chart.Name .Values.nameOverride | truncate 63 | trimSuffix "-" -}}
{{- end -}}

{{- define "weather-agent.fullname" -}}
{{- printf "%s-%s" .Release.Name (include "weather-agent.name" .) | truncate 63 | trimSuffix "-" -}}
{{- end -}}
