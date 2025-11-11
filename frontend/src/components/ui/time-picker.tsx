import * as React from "react"
import { Clock } from "lucide-react"

import { cn } from "@/lib/utils"
import { Button } from "@/components/ui/button"

interface TimePickerProps {
  time?: string
  onChange?: (time: string) => void
  placeholder?: string
  className?: string
}

export function TimePicker({
  time,
  onChange,
  placeholder = "选择时间",
  className,
}: TimePickerProps) {
  const [isOpen, setIsOpen] = React.useState(false)
  const [hours, setHours] = React.useState(time ? parseInt(time.split(":")[0]) : 12)
  const [minutes, setMinutes] = React.useState(time ? parseInt(time.split(":")[1]) : 0)

  const handleTimeChange = () => {
    const newTime = `${hours.toString().padStart(2, "0")}:${minutes.toString().padStart(2, "0")}`
    onChange?.(newTime)
    setIsOpen(false)
  }

  const handleHoursChange = (value: number) => {
    if (value >= 0 && value <= 23) {
      setHours(value)
    }
  }

  const handleMinutesChange = (value: number) => {
    if (value >= 0 && value <= 59) {
      setMinutes(value)
    }
  }

  const formatTime = () => {
    if (!time) return placeholder
    return time
  }

  return (
    <div className={cn("relative", className)}>
      <Button
        variant="outline"
        className="w-full justify-start text-left font-normal"
        onClick={() => setIsOpen(!isOpen)}
      >
        <Clock className="mr-2 h-4 w-4" />
        {formatTime()}
      </Button>
      
      {isOpen && (
        <div className="absolute top-full z-10 mt-1 w-full rounded-md border bg-popover p-4 shadow-md">
          <div className="flex items-center justify-center space-x-2">
            <div className="flex flex-col items-center">
              <div className="flex items-center">
                <button
                  className="h-8 w-8 rounded-md border border-input bg-background text-sm font-medium hover:bg-accent hover:text-accent-foreground"
                  onClick={() => handleHoursChange(hours + 1)}
                >
                  ▲
                </button>
              </div>
              <div className="my-1 h-10 w-16 rounded-md border border-input bg-background px-3 py-2 text-center text-2xl">
                {hours.toString().padStart(2, "0")}
              </div>
              <div className="flex items-center">
                <button
                  className="h-8 w-8 rounded-md border border-input bg-background text-sm font-medium hover:bg-accent hover:text-accent-foreground"
                  onClick={() => handleHoursChange(hours - 1)}
                >
                  ▼
                </button>
              </div>
            </div>
            
            <div className="text-2xl font-bold">:</div>
            
            <div className="flex flex-col items-center">
              <div className="flex items-center">
                <button
                  className="h-8 w-8 rounded-md border border-input bg-background text-sm font-medium hover:bg-accent hover:text-accent-foreground"
                  onClick={() => handleMinutesChange(minutes + 5)}
                >
                  ▲
                </button>
              </div>
              <div className="my-1 h-10 w-16 rounded-md border border-input bg-background px-3 py-2 text-center text-2xl">
                {minutes.toString().padStart(2, "0")}
              </div>
              <div className="flex items-center">
                <button
                  className="h-8 w-8 rounded-md border border-input bg-background text-sm font-medium hover:bg-accent hover:text-accent-foreground"
                  onClick={() => handleMinutesChange(minutes - 5)}
                >
                  ▼
                </button>
              </div>
            </div>
          </div>
          
          <div className="mt-4 flex justify-end space-x-2">
            <Button
              variant="outline"
              size="sm"
              onClick={() => setIsOpen(false)}
            >
              取消
            </Button>
            <Button size="sm" onClick={handleTimeChange}>
              确定
            </Button>
          </div>
        </div>
      )}
    </div>
  )
}